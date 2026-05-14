from __future__ import annotations

"""Canary deployment & rollback for models, indexes, and parameters.

Provides:
- Canary releases: gradually shift traffic to new configuration
- Automatic rollback: revert if error rate exceeds threshold
- Configuration snapshots: save/restore full pipeline configuration
- A/B experiment support: tag requests with experiment variants

Environment variables:
- KB_CANARY_ENABLED: true/false (default: false)
- KB_CANARY_ERROR_THRESHOLD: error rate to trigger rollback (default: 0.1)
- KB_CANARY_MIN_REQUESTS: min requests before evaluating canary (default: 50)
"""

import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.canary")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS config_snapshots (
    snapshot_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    config_json TEXT NOT NULL,
    created_by TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_snap_active ON config_snapshots(is_active);

CREATE TABLE IF NOT EXISTS canary_deployments (
    deploy_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    baseline_snapshot_id TEXT NOT NULL,
    canary_snapshot_id TEXT NOT NULL,
    rollout_pct REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'PENDING',
    auto_rollback INTEGER NOT NULL DEFAULT 1,
    error_threshold REAL NOT NULL DEFAULT 0.1,
    min_requests INTEGER NOT NULL DEFAULT 50,
    baseline_requests INTEGER NOT NULL DEFAULT 0,
    canary_requests INTEGER NOT NULL DEFAULT 0,
    baseline_errors INTEGER NOT NULL DEFAULT 0,
    canary_errors INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    finished_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_canary_status ON canary_deployments(status);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ConfigSnapshot:
    snapshot_id: str
    name: str
    description: str
    config: Dict[str, Any]
    created_by: str
    created_at: str
    is_active: bool


@dataclass
class CanaryDeployment:
    deploy_id: str
    name: str
    baseline_snapshot_id: str
    canary_snapshot_id: str
    rollout_pct: float
    status: str
    auto_rollback: bool
    error_threshold: float
    min_requests: int
    baseline_requests: int
    canary_requests: int
    baseline_errors: int
    canary_errors: int
    created_at: str
    updated_at: str
    finished_at: Optional[str] = None

    @property
    def canary_error_rate(self) -> float:
        if self.canary_requests == 0:
            return 0.0
        return self.canary_errors / self.canary_requests

    @property
    def baseline_error_rate(self) -> float:
        if self.baseline_requests == 0:
            return 0.0
        return self.baseline_errors / self.baseline_requests

    @property
    def should_rollback(self) -> bool:
        if not self.auto_rollback:
            return False
        if self.canary_requests < self.min_requests:
            return False
        return self.canary_error_rate > self.error_threshold


class CanaryManager:
    """Manages canary deployments and configuration snapshots."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_CANARY_ENABLED", "false") or "false").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_CANARY_DB_PATH", "./data/kb_canary.db")
        self._error_threshold = float(os.getenv("KB_CANARY_ERROR_THRESHOLD", "0.1") or "0.1")
        self._min_requests = int(os.getenv("KB_CANARY_MIN_REQUESTS", "50") or "50")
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

    def save_snapshot(
        self, *, name: str, config: Dict[str, Any],
        description: str = "", created_by: str = "",
        set_active: bool = False,
    ) -> str:
        sid = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                if set_active:
                    conn.execute("UPDATE config_snapshots SET is_active=0 WHERE is_active=1")
                conn.execute(
                    """INSERT INTO config_snapshots
                       (snapshot_id, name, description, config_json, created_by, created_at, is_active)
                       VALUES (?,?,?,?,?,?,?)""",
                    (sid, name, description, json.dumps(config, ensure_ascii=False),
                     created_by, now, int(set_active)),
                )
                conn.commit()
            finally:
                conn.close()
        return sid

    def get_active_snapshot(self) -> Optional[ConfigSnapshot]:
        if not self.enabled:
            return None
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM config_snapshots WHERE is_active=1 LIMIT 1"
            ).fetchone()
            if not row:
                return None
            return ConfigSnapshot(
                snapshot_id=row["snapshot_id"],
                name=row["name"],
                description=row["description"],
                config=json.loads(row["config_json"] or "{}"),
                created_by=row["created_by"],
                created_at=row["created_at"],
                is_active=True,
            )
        finally:
            conn.close()

    def restore_snapshot(self, snapshot_id: str) -> Optional[ConfigSnapshot]:
        """Set a snapshot as the active configuration."""
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM config_snapshots WHERE snapshot_id=?", (snapshot_id,)
                ).fetchone()
                if not row:
                    return None
                conn.execute("UPDATE config_snapshots SET is_active=0 WHERE is_active=1")
                conn.execute(
                    "UPDATE config_snapshots SET is_active=1 WHERE snapshot_id=?",
                    (snapshot_id,),
                )
                conn.commit()
                return ConfigSnapshot(
                    snapshot_id=row["snapshot_id"],
                    name=row["name"],
                    description=row["description"],
                    config=json.loads(row["config_json"] or "{}"),
                    created_by=row["created_by"],
                    created_at=row["created_at"],
                    is_active=True,
                )
            finally:
                conn.close()

    def list_snapshots(self, limit: int = 50) -> List[ConfigSnapshot]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM config_snapshots ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [
                ConfigSnapshot(
                    snapshot_id=r["snapshot_id"],
                    name=r["name"],
                    description=r["description"],
                    config=json.loads(r["config_json"] or "{}"),
                    created_by=r["created_by"],
                    created_at=r["created_at"],
                    is_active=bool(r["is_active"]),
                )
                for r in rows
            ]
        finally:
            conn.close()

    def create_canary(
        self, *, name: str, baseline_snapshot_id: str, canary_snapshot_id: str,
        rollout_pct: float = 10.0,
    ) -> str:
        deploy_id = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO canary_deployments
                       (deploy_id, name, baseline_snapshot_id, canary_snapshot_id,
                        rollout_pct, status, auto_rollback, error_threshold, min_requests,
                        baseline_requests, canary_requests, baseline_errors, canary_errors,
                        created_at, updated_at)
                       VALUES (?,?,?,?,?,'ACTIVE',1,?,?,0,0,0,0,?,?)""",
                    (deploy_id, name, baseline_snapshot_id, canary_snapshot_id,
                     rollout_pct, self._error_threshold, self._min_requests, now, now),
                )
                conn.commit()
            finally:
                conn.close()
        LOGGER.info("canary created: %s rollout=%.1f%%", name, rollout_pct)
        return deploy_id

    def record_request(self, deploy_id: str, is_canary: bool, is_error: bool) -> Optional[str]:
        """Record a request outcome. Returns 'rollback' if auto-rollback triggered."""
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                if is_canary:
                    err_inc = 1 if is_error else 0
                    conn.execute(
                        """UPDATE canary_deployments SET
                           canary_requests=canary_requests+1,
                           canary_errors=canary_errors+?,
                           updated_at=? WHERE deploy_id=? AND status='ACTIVE'""",
                        (err_inc, now, deploy_id),
                    )
                else:
                    err_inc = 1 if is_error else 0
                    conn.execute(
                        """UPDATE canary_deployments SET
                           baseline_requests=baseline_requests+1,
                           baseline_errors=baseline_errors+?,
                           updated_at=? WHERE deploy_id=? AND status='ACTIVE'""",
                        (err_inc, now, deploy_id),
                    )
                conn.commit()

                row = conn.execute(
                    "SELECT * FROM canary_deployments WHERE deploy_id=?", (deploy_id,)
                ).fetchone()
                if row:
                    dep = self._row_to_deployment(row)
                    if dep.should_rollback:
                        conn.execute(
                            "UPDATE canary_deployments SET status='ROLLED_BACK', finished_at=?, updated_at=? WHERE deploy_id=?",
                            (now, now, deploy_id),
                        )
                        self.restore_snapshot(dep.baseline_snapshot_id)
                        conn.commit()
                        LOGGER.warning(
                            "canary auto-rollback: %s error_rate=%.2f threshold=%.2f",
                            dep.name, dep.canary_error_rate, dep.error_threshold,
                        )
                        return "rollback"
            finally:
                conn.close()
        return None

    def promote_canary(self, deploy_id: str) -> bool:
        """Promote canary to full rollout."""
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT canary_snapshot_id FROM canary_deployments WHERE deploy_id=? AND status='ACTIVE'",
                    (deploy_id,),
                ).fetchone()
                if not row:
                    return False
                conn.execute(
                    "UPDATE canary_deployments SET status='PROMOTED', rollout_pct=100, finished_at=?, updated_at=? WHERE deploy_id=?",
                    (now, now, deploy_id),
                )
                conn.commit()
                self.restore_snapshot(row["canary_snapshot_id"])
                return True
            finally:
                conn.close()

    def get_active_deployment(self) -> Optional[CanaryDeployment]:
        if not self.enabled:
            return None
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM canary_deployments WHERE status='ACTIVE' LIMIT 1"
            ).fetchone()
            return self._row_to_deployment(row) if row else None
        finally:
            conn.close()

    def _row_to_deployment(self, row: sqlite3.Row) -> CanaryDeployment:
        return CanaryDeployment(
            deploy_id=row["deploy_id"],
            name=row["name"],
            baseline_snapshot_id=row["baseline_snapshot_id"],
            canary_snapshot_id=row["canary_snapshot_id"],
            rollout_pct=row["rollout_pct"],
            status=row["status"],
            auto_rollback=bool(row["auto_rollback"]),
            error_threshold=row["error_threshold"],
            min_requests=row["min_requests"],
            baseline_requests=row["baseline_requests"],
            canary_requests=row["canary_requests"],
            baseline_errors=row["baseline_errors"],
            canary_errors=row["canary_errors"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            finished_at=row["finished_at"],
        )


_mgr: Optional[CanaryManager] = None
_lock = threading.Lock()


def get_canary_manager() -> CanaryManager:
    global _mgr
    if _mgr is not None:
        return _mgr
    with _lock:
        if _mgr is None:
            _mgr = CanaryManager()
    return _mgr
