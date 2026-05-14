from __future__ import annotations

"""Index sharding & hot/cold tiering.

Provides:
- Hot tier: frequently accessed datasets kept in-memory/fast storage
- Warm tier: moderately accessed datasets with standard indexing
- Cold tier: archived datasets with reduced resources
- Auto-tiering: promote/demote based on access frequency
- Shard management: logical partitioning for large datasets

Environment variables:
- KB_INDEX_TIERING_ENABLED: true/false (default: false)
- KB_HOT_TIER_MAX_DATASETS: max datasets in hot tier (default: 10)
- KB_WARM_TO_COLD_DAYS: days without access before cold demotion (default: 30)
- KB_HOT_TO_WARM_DAYS: days without access before warm demotion (default: 7)
"""

import json
import logging
import os
import sqlite3
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.index_tiering")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS dataset_tiers (
    dataset_id TEXT PRIMARY KEY,
    tier TEXT NOT NULL DEFAULT 'warm',
    access_count INTEGER NOT NULL DEFAULT 0,
    last_accessed_at TEXT,
    promoted_at TEXT,
    demoted_at TEXT,
    shard_count INTEGER NOT NULL DEFAULT 1,
    config_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS access_log (
    log_id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL,
    access_type TEXT NOT NULL DEFAULT 'search',
    latency_ms REAL NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_access_dataset ON access_log(dataset_id, created_at);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class DatasetTierInfo:
    dataset_id: str
    tier: str  # hot | warm | cold
    access_count: int
    last_accessed_at: Optional[str]
    shard_count: int
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TieringAction:
    dataset_id: str
    from_tier: str
    to_tier: str
    reason: str


class IndexTieringManager:
    """Manages hot/warm/cold tiering for dataset indexes."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_INDEX_TIERING_ENABLED", "false") or "false").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_INDEX_TIERING_DB_PATH", "./data/kb_tiering.db")
        self._max_hot = int(os.getenv("KB_HOT_TIER_MAX_DATASETS", "10") or "10")
        self._hot_to_warm_days = int(os.getenv("KB_HOT_TO_WARM_DAYS", "7") or "7")
        self._warm_to_cold_days = int(os.getenv("KB_WARM_TO_COLD_DAYS", "30") or "30")
        self._lock = threading.Lock()
        if self.enabled:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=5)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(_SCHEMA)
            conn.commit()
        finally:
            conn.close()

    def record_access(self, dataset_id: str, access_type: str = "search", latency_ms: float = 0) -> None:
        """Record a dataset access event for tiering decisions."""
        if not self.enabled:
            return
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "INSERT INTO access_log (log_id, dataset_id, access_type, latency_ms, created_at) VALUES (?,?,?,?,?)",
                    (uuid.uuid4().hex[:16], dataset_id, access_type, latency_ms, now),
                )
                conn.execute(
                    """INSERT INTO dataset_tiers (dataset_id, tier, access_count, last_accessed_at, updated_at)
                       VALUES (?, 'warm', 1, ?, ?)
                       ON CONFLICT(dataset_id) DO UPDATE SET
                           access_count = access_count + 1,
                           last_accessed_at = ?,
                           updated_at = ?""",
                    (dataset_id, now, now, now, now),
                )
                conn.commit()
            finally:
                conn.close()

    def get_tier_info(self, dataset_id: str) -> DatasetTierInfo:
        if not self.enabled:
            return DatasetTierInfo(dataset_id=dataset_id, tier="warm", access_count=0,
                                  last_accessed_at=None, shard_count=1)
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM dataset_tiers WHERE dataset_id=?", (dataset_id,)
            ).fetchone()
            if not row:
                return DatasetTierInfo(dataset_id=dataset_id, tier="warm", access_count=0,
                                      last_accessed_at=None, shard_count=1)
            return DatasetTierInfo(
                dataset_id=row["dataset_id"],
                tier=row["tier"],
                access_count=row["access_count"],
                last_accessed_at=row["last_accessed_at"],
                shard_count=row["shard_count"],
                config=json.loads(row["config_json"] or "{}"),
            )
        finally:
            conn.close()

    def set_tier(self, dataset_id: str, tier: str) -> None:
        if tier not in ("hot", "warm", "cold"):
            raise ValueError(f"invalid tier: {tier}")
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO dataset_tiers (dataset_id, tier, access_count, updated_at)
                       VALUES (?, ?, 0, ?)
                       ON CONFLICT(dataset_id) DO UPDATE SET tier=?, updated_at=?""",
                    (dataset_id, tier, now, tier, now),
                )
                conn.commit()
            finally:
                conn.close()

    def auto_tier(self) -> List[TieringAction]:
        """Run auto-tiering: promote hot datasets, demote inactive ones."""
        if not self.enabled:
            return []

        actions: List[TieringAction] = []
        now = datetime.now(timezone.utc)
        hot_cutoff = (now - timedelta(days=self._hot_to_warm_days)).isoformat()
        cold_cutoff = (now - timedelta(days=self._warm_to_cold_days)).isoformat()

        conn = self._connect()
        try:
            # Demote hot → warm if not accessed recently
            rows = conn.execute(
                "SELECT * FROM dataset_tiers WHERE tier='hot' AND last_accessed_at < ?",
                (hot_cutoff,),
            ).fetchall()
            for r in rows:
                actions.append(TieringAction(
                    dataset_id=r["dataset_id"], from_tier="hot",
                    to_tier="warm", reason=f"no access in {self._hot_to_warm_days} days",
                ))

            # Demote warm → cold if not accessed recently
            rows = conn.execute(
                "SELECT * FROM dataset_tiers WHERE tier='warm' AND last_accessed_at < ?",
                (cold_cutoff,),
            ).fetchall()
            for r in rows:
                actions.append(TieringAction(
                    dataset_id=r["dataset_id"], from_tier="warm",
                    to_tier="cold", reason=f"no access in {self._warm_to_cold_days} days",
                ))

            # Promote frequently accessed warm → hot
            hot_count = conn.execute(
                "SELECT COUNT(*) as c FROM dataset_tiers WHERE tier='hot'"
            ).fetchone()["c"]
            available_hot_slots = max(0, self._max_hot - hot_count)

            if available_hot_slots > 0:
                candidates = conn.execute(
                    """SELECT * FROM dataset_tiers
                       WHERE tier='warm' AND last_accessed_at >= ?
                       ORDER BY access_count DESC LIMIT ?""",
                    (hot_cutoff, available_hot_slots),
                ).fetchall()
                for r in candidates:
                    if r["access_count"] > 100:
                        actions.append(TieringAction(
                            dataset_id=r["dataset_id"], from_tier="warm",
                            to_tier="hot", reason=f"high access count: {r['access_count']}",
                        ))
        finally:
            conn.close()

        # Apply actions
        for action in actions:
            self.set_tier(action.dataset_id, action.to_tier)
            LOGGER.info("auto-tier: %s %s→%s (%s)", action.dataset_id,
                        action.from_tier, action.to_tier, action.reason)

        return actions

    def get_all_tiers(self) -> Dict[str, List[DatasetTierInfo]]:
        if not self.enabled:
            return {"hot": [], "warm": [], "cold": []}
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM dataset_tiers ORDER BY access_count DESC").fetchall()
            result: Dict[str, List[DatasetTierInfo]] = {"hot": [], "warm": [], "cold": []}
            for r in rows:
                info = DatasetTierInfo(
                    dataset_id=r["dataset_id"],
                    tier=r["tier"],
                    access_count=r["access_count"],
                    last_accessed_at=r["last_accessed_at"],
                    shard_count=r["shard_count"],
                    config=json.loads(r["config_json"] or "{}"),
                )
                result.setdefault(info.tier, []).append(info)
            return result
        finally:
            conn.close()

    def set_shard_count(self, dataset_id: str, shard_count: int) -> None:
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE dataset_tiers SET shard_count=?, updated_at=? WHERE dataset_id=?",
                    (shard_count, now, dataset_id),
                )
                conn.commit()
            finally:
                conn.close()


_mgr: Optional[IndexTieringManager] = None
_lock = threading.Lock()


def get_tiering_manager() -> IndexTieringManager:
    global _mgr
    if _mgr is not None:
        return _mgr
    with _lock:
        if _mgr is None:
            _mgr = IndexTieringManager()
    return _mgr
