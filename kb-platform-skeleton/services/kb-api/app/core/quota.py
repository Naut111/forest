from __future__ import annotations

"""Per-tenant resource quota management.

Tracks and enforces limits on:
- storage_bytes: total bytes stored per tenant
- file_count: number of active (non-deleted) files per tenant
- daily_queries: search queries per day per tenant

Quotas are stored in SQLite for persistence and enforced at the API layer.

Environment variables:
- KB_QUOTA_ENABLED: true/false (default: false)
- KB_QUOTA_DB_PATH: SQLite path (default: ./data/kb_quota.db)
- KB_QUOTA_DEFAULT_STORAGE_BYTES: default max bytes (default: 10GB)
- KB_QUOTA_DEFAULT_FILE_COUNT: default max files (default: 10000)
- KB_QUOTA_DEFAULT_DAILY_QUERIES: default max queries/day (default: 50000)
"""

import logging
import os
import sqlite3
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

LOGGER = logging.getLogger("kb.quota")

_10GB = 10 * 1024 * 1024 * 1024

_SCHEMA = """
CREATE TABLE IF NOT EXISTS tenant_quotas (
    tenant_id TEXT PRIMARY KEY,
    max_storage_bytes INTEGER NOT NULL,
    max_file_count INTEGER NOT NULL,
    max_daily_queries INTEGER NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tenant_usage (
    tenant_id TEXT PRIMARY KEY,
    storage_bytes INTEGER NOT NULL DEFAULT 0,
    file_count INTEGER NOT NULL DEFAULT 0,
    daily_queries INTEGER NOT NULL DEFAULT 0,
    query_date TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);
"""


@dataclass
class QuotaInfo:
    tenant_id: str
    max_storage_bytes: int
    max_file_count: int
    max_daily_queries: int
    used_storage_bytes: int
    used_file_count: int
    used_daily_queries: int

    @property
    def storage_remaining(self) -> int:
        return max(0, self.max_storage_bytes - self.used_storage_bytes)

    @property
    def files_remaining(self) -> int:
        return max(0, self.max_file_count - self.used_file_count)

    @property
    def queries_remaining(self) -> int:
        return max(0, self.max_daily_queries - self.used_daily_queries)


class QuotaManager:
    """Per-tenant quota tracking and enforcement backed by SQLite."""

    def __init__(
        self,
        db_path: Optional[str] = None,
        enabled: Optional[bool] = None,
        default_storage_bytes: Optional[int] = None,
        default_file_count: Optional[int] = None,
        default_daily_queries: Optional[int] = None,
    ) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_QUOTA_ENABLED", "false") or "false").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_QUOTA_DB_PATH", "./data/kb_quota.db")
        self._default_storage = default_storage_bytes or int(
            os.getenv("KB_QUOTA_DEFAULT_STORAGE_BYTES", str(_10GB)) or str(_10GB)
        )
        self._default_files = default_file_count or int(
            os.getenv("KB_QUOTA_DEFAULT_FILE_COUNT", "10000") or "10000"
        )
        self._default_queries = default_daily_queries or int(
            os.getenv("KB_QUOTA_DEFAULT_DAILY_QUERIES", "50000") or "50000"
        )
        self._lock = threading.Lock()

        if self.enabled:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=5)
        conn.execute("PRAGMA journal_mode = WAL")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(_SCHEMA)
            conn.commit()
        finally:
            conn.close()

    def _today(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _ensure_quota(self, conn: sqlite3.Connection, tenant_id: str) -> None:
        """Insert default quota row if it doesn't exist."""
        existing = conn.execute(
            "SELECT 1 FROM tenant_quotas WHERE tenant_id = ?", (tenant_id,),
        ).fetchone()
        if not existing:
            conn.execute(
                """INSERT INTO tenant_quotas (tenant_id, max_storage_bytes, max_file_count, max_daily_queries, updated_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (tenant_id, self._default_storage, self._default_files, self._default_queries, self._now_iso()),
            )

    def _ensure_usage(self, conn: sqlite3.Connection, tenant_id: str) -> None:
        """Insert usage row if it doesn't exist, or reset daily queries if day changed."""
        row = conn.execute(
            "SELECT query_date FROM tenant_usage WHERE tenant_id = ?", (tenant_id,),
        ).fetchone()
        today = self._today()
        if not row:
            conn.execute(
                """INSERT INTO tenant_usage (tenant_id, storage_bytes, file_count, daily_queries, query_date, updated_at)
                   VALUES (?, 0, 0, 0, ?, ?)""",
                (tenant_id, today, self._now_iso()),
            )
        elif row["query_date"] != today:
            conn.execute(
                "UPDATE tenant_usage SET daily_queries = 0, query_date = ?, updated_at = ? WHERE tenant_id = ?",
                (today, self._now_iso(), tenant_id),
            )

    def get_quota_info(self, tenant_id: str) -> QuotaInfo:
        """Get current quota and usage for a tenant."""
        if not self.enabled:
            return QuotaInfo(
                tenant_id=tenant_id,
                max_storage_bytes=self._default_storage,
                max_file_count=self._default_files,
                max_daily_queries=self._default_queries,
                used_storage_bytes=0,
                used_file_count=0,
                used_daily_queries=0,
            )
        with self._lock:
            conn = self._connect()
            try:
                self._ensure_quota(conn, tenant_id)
                self._ensure_usage(conn, tenant_id)
                conn.commit()

                q = conn.execute(
                    "SELECT * FROM tenant_quotas WHERE tenant_id = ?", (tenant_id,),
                ).fetchone()
                u = conn.execute(
                    "SELECT * FROM tenant_usage WHERE tenant_id = ?", (tenant_id,),
                ).fetchone()
                return QuotaInfo(
                    tenant_id=tenant_id,
                    max_storage_bytes=q["max_storage_bytes"],
                    max_file_count=q["max_file_count"],
                    max_daily_queries=q["max_daily_queries"],
                    used_storage_bytes=u["storage_bytes"],
                    used_file_count=u["file_count"],
                    used_daily_queries=u["daily_queries"],
                )
            finally:
                conn.close()

    def check_upload_allowed(self, tenant_id: str, file_size_bytes: int) -> tuple[bool, str]:
        """Check if a file upload is allowed under quota. Returns (allowed, reason)."""
        if not self.enabled:
            return True, ""
        info = self.get_quota_info(tenant_id)
        if info.used_file_count >= info.max_file_count:
            return False, f"file count quota exceeded ({info.used_file_count}/{info.max_file_count})"
        if info.used_storage_bytes + file_size_bytes > info.max_storage_bytes:
            return False, (
                f"storage quota exceeded "
                f"({info.used_storage_bytes + file_size_bytes}/{info.max_storage_bytes} bytes)"
            )
        return True, ""

    def check_query_allowed(self, tenant_id: str) -> tuple[bool, str]:
        """Check if a search query is allowed under quota."""
        if not self.enabled:
            return True, ""
        info = self.get_quota_info(tenant_id)
        if info.used_daily_queries >= info.max_daily_queries:
            return False, f"daily query quota exceeded ({info.used_daily_queries}/{info.max_daily_queries})"
        return True, ""

    def record_upload(self, tenant_id: str, file_size_bytes: int) -> None:
        """Record a file upload (increment file count and storage usage)."""
        if not self.enabled:
            return
        with self._lock:
            conn = self._connect()
            try:
                self._ensure_usage(conn, tenant_id)
                conn.execute(
                    """UPDATE tenant_usage
                       SET storage_bytes = storage_bytes + ?,
                           file_count = file_count + 1,
                           updated_at = ?
                       WHERE tenant_id = ?""",
                    (file_size_bytes, self._now_iso(), tenant_id),
                )
                conn.commit()
            finally:
                conn.close()

    def record_delete(self, tenant_id: str, file_size_bytes: int) -> None:
        """Record a file deletion (decrement file count and storage usage)."""
        if not self.enabled:
            return
        with self._lock:
            conn = self._connect()
            try:
                self._ensure_usage(conn, tenant_id)
                conn.execute(
                    """UPDATE tenant_usage
                       SET storage_bytes = MAX(0, storage_bytes - ?),
                           file_count = MAX(0, file_count - 1),
                           updated_at = ?
                       WHERE tenant_id = ?""",
                    (file_size_bytes, self._now_iso(), tenant_id),
                )
                conn.commit()
            finally:
                conn.close()

    def record_query(self, tenant_id: str) -> None:
        """Record a search query (increment daily query count)."""
        if not self.enabled:
            return
        with self._lock:
            conn = self._connect()
            try:
                self._ensure_usage(conn, tenant_id)
                conn.execute(
                    """UPDATE tenant_usage
                       SET daily_queries = daily_queries + 1,
                           updated_at = ?
                       WHERE tenant_id = ?""",
                    (self._now_iso(), tenant_id),
                )
                conn.commit()
            finally:
                conn.close()

    def set_tenant_quota(
        self,
        tenant_id: str,
        *,
        max_storage_bytes: Optional[int] = None,
        max_file_count: Optional[int] = None,
        max_daily_queries: Optional[int] = None,
    ) -> QuotaInfo:
        """Set custom quota limits for a specific tenant."""
        if not self.enabled:
            return self.get_quota_info(tenant_id)
        with self._lock:
            conn = self._connect()
            try:
                self._ensure_quota(conn, tenant_id)
                self._ensure_usage(conn, tenant_id)

                updates = []
                params: list[Any] = []
                if max_storage_bytes is not None:
                    updates.append("max_storage_bytes = ?")
                    params.append(max_storage_bytes)
                if max_file_count is not None:
                    updates.append("max_file_count = ?")
                    params.append(max_file_count)
                if max_daily_queries is not None:
                    updates.append("max_daily_queries = ?")
                    params.append(max_daily_queries)
                if updates:
                    updates.append("updated_at = ?")
                    params.append(self._now_iso())
                    params.append(tenant_id)
                    conn.execute(
                        f"UPDATE tenant_quotas SET {', '.join(updates)} WHERE tenant_id = ?",
                        params,
                    )
                conn.commit()
            finally:
                conn.close()
        return self.get_quota_info(tenant_id)


_manager: Optional[QuotaManager] = None


def get_quota_manager() -> QuotaManager:
    global _manager
    if _manager is None:
        _manager = QuotaManager()
    return _manager
