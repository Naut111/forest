from __future__ import annotations

"""Persistent audit log — writes structured audit events to SQLite.

Every significant action (search, upload, delete, reingest, config change)
is logged with tenant/actor/trace context for compliance and post-mortem.

Environment variables:
- KB_AUDIT_DB_PATH: SQLite database path (default: ./data/kb_audit.db)
- KB_AUDIT_ENABLED: true/false (default: true)
"""

import json
import logging
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

LOGGER = logging.getLogger("kb.audit")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    audit_id TEXT PRIMARY KEY,
    ts TEXT NOT NULL,
    action TEXT NOT NULL,
    tenant_id TEXT NOT NULL DEFAULT '',
    space_id TEXT NOT NULL DEFAULT '',
    actor TEXT NOT NULL DEFAULT '',
    trace_id TEXT NOT NULL DEFAULT '',
    request_id TEXT NOT NULL DEFAULT '',
    resource_type TEXT NOT NULL DEFAULT '',
    resource_id TEXT NOT NULL DEFAULT '',
    detail_json TEXT NOT NULL DEFAULT '{}',
    outcome TEXT NOT NULL DEFAULT 'ok'
);
CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_log(ts);
CREATE INDEX IF NOT EXISTS idx_audit_tenant ON audit_log(tenant_id, action);
CREATE INDEX IF NOT EXISTS idx_audit_resource ON audit_log(resource_type, resource_id);
"""


class AuditLogger:
    """Thread-safe audit event writer backed by SQLite."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_AUDIT_ENABLED", "true") or "true").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_AUDIT_DB_PATH", "./data/kb_audit.db")
        self._lock = threading.Lock()
        if self.enabled:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=5)
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(_SCHEMA)
            conn.commit()
        finally:
            conn.close()

    def log(
        self,
        action: str,
        *,
        tenant_id: str = "",
        space_id: str = "",
        actor: str = "",
        trace_id: str = "",
        request_id: str = "",
        resource_type: str = "",
        resource_id: str = "",
        detail: Optional[Dict[str, Any]] = None,
        outcome: str = "ok",
    ) -> None:
        """Write an audit event. Non-blocking — failures are logged but don't propagate."""
        if not self.enabled:
            return
        audit_id = uuid.uuid4().hex
        ts = datetime.now(timezone.utc).isoformat()
        detail_json = json.dumps(detail or {}, ensure_ascii=False, default=str)

        try:
            with self._lock:
                conn = self._connect()
                try:
                    conn.execute(
                        """INSERT INTO audit_log
                           (audit_id, ts, action, tenant_id, space_id, actor, trace_id,
                            request_id, resource_type, resource_id, detail_json, outcome)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (audit_id, ts, action, tenant_id, space_id, actor, trace_id,
                         request_id, resource_type, resource_id, detail_json, outcome),
                    )
                    conn.commit()
                finally:
                    conn.close()
        except Exception as exc:
            LOGGER.warning("audit write failed: %s", exc)

    def query(
        self,
        *,
        tenant_id: Optional[str] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Query audit events (for admin/debug). Returns list of dicts."""
        if not self.enabled:
            return []
        conn = self._connect()
        try:
            conn.row_factory = sqlite3.Row
            clauses = []
            params: list[Any] = []
            if tenant_id:
                clauses.append("tenant_id = ?")
                params.append(tenant_id)
            if action:
                clauses.append("action = ?")
                params.append(action)
            if resource_type:
                clauses.append("resource_type = ?")
                params.append(resource_type)
            if resource_id:
                clauses.append("resource_id = ?")
                params.append(resource_id)
            where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
            params.append(min(max(1, limit), 1000))
            rows = conn.execute(
                f"SELECT * FROM audit_log{where} ORDER BY ts DESC LIMIT ?", params,
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()


_audit: Optional[AuditLogger] = None


def get_audit_logger() -> AuditLogger:
    global _audit
    if _audit is None:
        _audit = AuditLogger()
    return _audit


def audit_event(
    action: str,
    *,
    resource_type: str = "",
    resource_id: str = "",
    detail: Optional[Dict[str, Any]] = None,
    outcome: str = "ok",
) -> None:
    """Convenience function that auto-fills context from the current request."""
    try:
        from .request_context import get_request_context
        rctx = get_request_context()
        get_audit_logger().log(
            action,
            tenant_id=rctx.tenant_id,
            space_id=rctx.space_id,
            actor=rctx.actor,
            trace_id=rctx.trace_id,
            request_id=rctx.request_id,
            resource_type=resource_type,
            resource_id=resource_id,
            detail=detail,
            outcome=outcome,
        )
    except Exception as exc:
        LOGGER.debug("audit_event skipped (no request context): %s", exc)
