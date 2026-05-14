from __future__ import annotations

"""User feedback loop — collect and query thumbs-up/down feedback.

Stores feedback in a SQLite database for durability. Supports:
- Submitting per-query feedback (thumbs up/down, optional comment, relevance)
- Querying aggregate statistics per tenant/space/time range
- Exporting feedback for offline analysis and model tuning

Environment variables:
- KB_FEEDBACK_ENABLED: true/false (default: true)
- KB_FEEDBACK_DB_PATH: SQLite database path (default: /data/feedback.db)
"""

import json
import logging
import os
import sqlite3
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.feedback")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id TEXT PRIMARY KEY,
    ts TEXT NOT NULL,
    tenant_id TEXT NOT NULL DEFAULT '',
    space_id TEXT NOT NULL DEFAULT '',
    actor TEXT NOT NULL DEFAULT '',
    query TEXT NOT NULL DEFAULT '',
    search_request_id TEXT NOT NULL DEFAULT '',
    trace_id TEXT NOT NULL DEFAULT '',
    rating TEXT NOT NULL DEFAULT 'neutral',
    comment TEXT NOT NULL DEFAULT '',
    relevance_scores TEXT NOT NULL DEFAULT '[]',
    cited_doc_ids TEXT NOT NULL DEFAULT '[]',
    extra_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_fb_tenant ON feedback(tenant_id, ts);
CREATE INDEX IF NOT EXISTS idx_fb_rating ON feedback(rating, ts);
CREATE INDEX IF NOT EXISTS idx_fb_request ON feedback(search_request_id);
"""


@dataclass
class FeedbackEntry:
    feedback_id: str
    ts: str
    tenant_id: str = ""
    space_id: str = ""
    actor: str = ""
    query: str = ""
    search_request_id: str = ""
    trace_id: str = ""
    rating: str = "neutral"  # up | down | neutral
    comment: str = ""
    relevance_scores: List[float] = field(default_factory=list)
    cited_doc_ids: List[str] = field(default_factory=list)
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FeedbackStats:
    total: int = 0
    up: int = 0
    down: int = 0
    neutral: int = 0
    satisfaction_rate: float = 0.0


class FeedbackStore:
    """SQLite-backed feedback storage."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is not None:
            self.enabled = enabled
        else:
            self.enabled = (os.getenv("KB_FEEDBACK_ENABLED", "true") or "true").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self._db_path = db_path or (os.getenv("KB_FEEDBACK_DB_PATH", "/data/feedback.db") or "/data/feedback.db")
        self._lock = threading.Lock()
        self._local = threading.local()
        if self.enabled:
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self._db_path, check_same_thread=False)
            conn.execute("PRAGMA journal_mode=WAL")
            self._local.conn = conn
        return conn

    def _init_schema(self) -> None:
        try:
            conn = self._connect()
            conn.executescript(_SCHEMA)
        except Exception as exc:
            LOGGER.warning("feedback schema init failed: %s", exc)
            self.enabled = False

    def submit(
        self,
        *,
        rating: str,
        query: str = "",
        search_request_id: str = "",
        tenant_id: str = "",
        space_id: str = "",
        actor: str = "",
        trace_id: str = "",
        comment: str = "",
        relevance_scores: Optional[List[float]] = None,
        cited_doc_ids: Optional[List[str]] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Submit feedback. Returns the feedback_id."""
        if not self.enabled:
            return ""

        if rating not in ("up", "down", "neutral"):
            rating = "neutral"

        feedback_id = uuid.uuid4().hex
        ts = datetime.now(timezone.utc).isoformat()
        rel_json = json.dumps(relevance_scores or [], default=str)
        doc_json = json.dumps(cited_doc_ids or [], default=str)
        extra_json = json.dumps(extra or {}, ensure_ascii=False, default=str)

        try:
            with self._lock:
                conn = self._connect()
                conn.execute(
                    """INSERT INTO feedback
                    (feedback_id, ts, tenant_id, space_id, actor, query,
                     search_request_id, trace_id, rating, comment,
                     relevance_scores, cited_doc_ids, extra_json)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (feedback_id, ts, tenant_id, space_id, actor, query,
                     search_request_id, trace_id, rating, comment,
                     rel_json, doc_json, extra_json),
                )
                conn.commit()
            return feedback_id
        except Exception as exc:
            LOGGER.warning("feedback submit failed: %s", exc)
            return ""

    def get_stats(
        self,
        *,
        tenant_id: str = "",
        since: str = "",
        until: str = "",
    ) -> FeedbackStats:
        """Get aggregate feedback statistics."""
        if not self.enabled:
            return FeedbackStats()

        try:
            conn = self._connect()
            conditions = []
            params: List[Any] = []
            if tenant_id:
                conditions.append("tenant_id = ?")
                params.append(tenant_id)
            if since:
                conditions.append("ts >= ?")
                params.append(since)
            if until:
                conditions.append("ts <= ?")
                params.append(until)

            where = " AND ".join(conditions) if conditions else "1=1"

            row = conn.execute(
                f"""SELECT
                    COUNT(*) as total,
                    SUM(CASE WHEN rating='up' THEN 1 ELSE 0 END) as up,
                    SUM(CASE WHEN rating='down' THEN 1 ELSE 0 END) as down,
                    SUM(CASE WHEN rating='neutral' THEN 1 ELSE 0 END) as neutral
                FROM feedback WHERE {where}""",
                params,
            ).fetchone()

            total = row[0] or 0
            up = row[1] or 0
            down = row[2] or 0
            neutral = row[3] or 0
            satisfaction = round(up / max(1, up + down), 4) if (up + down) > 0 else 0.0

            return FeedbackStats(
                total=total, up=up, down=down, neutral=neutral,
                satisfaction_rate=satisfaction,
            )
        except Exception as exc:
            LOGGER.warning("feedback stats query failed: %s", exc)
            return FeedbackStats()

    def query_recent(
        self,
        *,
        tenant_id: str = "",
        rating: str = "",
        limit: int = 50,
    ) -> List[FeedbackEntry]:
        """Query recent feedback entries."""
        if not self.enabled:
            return []

        try:
            conn = self._connect()
            conditions = []
            params: List[Any] = []
            if tenant_id:
                conditions.append("tenant_id = ?")
                params.append(tenant_id)
            if rating:
                conditions.append("rating = ?")
                params.append(rating)

            where = " AND ".join(conditions) if conditions else "1=1"
            params.append(min(limit, 200))

            rows = conn.execute(
                f"""SELECT feedback_id, ts, tenant_id, space_id, actor, query,
                    search_request_id, trace_id, rating, comment,
                    relevance_scores, cited_doc_ids, extra_json
                FROM feedback WHERE {where} ORDER BY ts DESC LIMIT ?""",
                params,
            ).fetchall()

            entries: List[FeedbackEntry] = []
            for r in rows:
                entries.append(FeedbackEntry(
                    feedback_id=r[0],
                    ts=r[1],
                    tenant_id=r[2],
                    space_id=r[3],
                    actor=r[4],
                    query=r[5],
                    search_request_id=r[6],
                    trace_id=r[7],
                    rating=r[8],
                    comment=r[9],
                    relevance_scores=json.loads(r[10] or "[]"),
                    cited_doc_ids=json.loads(r[11] or "[]"),
                    extra=json.loads(r[12] or "{}"),
                ))
            return entries
        except Exception as exc:
            LOGGER.warning("feedback query failed: %s", exc)
            return []


_store: Optional[FeedbackStore] = None
_store_lock = threading.Lock()


def get_feedback_store() -> FeedbackStore:
    global _store
    if _store is not None:
        return _store
    with _store_lock:
        if _store is None:
            _store = FeedbackStore()
    return _store
