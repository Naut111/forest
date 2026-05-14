from __future__ import annotations

"""SQLite 持久化 Metadata Repository。

替换 InMemoryMetadataRepository，提供事务安全、进程重启不丢数据的持久化存储。
使用 WAL 模式以支持并发读写，并通过 threading.Lock 保证同进程内的写串行化。
"""

import json
import logging
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .repository import (
    DocumentIndexRecord,
    FileRecord,
    FileVersionRecord,
    IngestDeadLetterRecord,
    IngestJobRecord,
)

LOGGER = logging.getLogger("kb.metadata.sqlite")

_SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS files (
    file_id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL,
    folder_id TEXT,
    original_name TEXT NOT NULL,
    ext TEXT NOT NULL DEFAULT '',
    size_bytes INTEGER NOT NULL DEFAULT 0,
    sha256 TEXT NOT NULL DEFAULT '',
    storage_path TEXT NOT NULL DEFAULT '',
    is_deleted INTEGER NOT NULL DEFAULT 0,
    created_by TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    tag_ids_json TEXT NOT NULL DEFAULT '[]',
    attributes_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_files_tenant_space ON files(tenant_id, space_id);
CREATE INDEX IF NOT EXISTS idx_files_sha ON files(tenant_id, space_id, sha256);

CREATE TABLE IF NOT EXISTS file_versions (
    file_version_id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL,
    file_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    dataset_id TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    ingest_engine TEXT NOT NULL DEFAULT 'ragflow',
    status TEXT NOT NULL,
    error TEXT,
    lifecycle_status TEXT NOT NULL DEFAULT 'active',
    replaces_file_version_id TEXT,
    superseded_by_file_version_id TEXT,
    canonical_doc_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_fv_file ON file_versions(file_id);
CREATE INDEX IF NOT EXISTS idx_fv_status ON file_versions(tenant_id, space_id, status);

CREATE TABLE IF NOT EXISTS ingest_jobs (
    job_id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL,
    file_version_id TEXT NOT NULL,
    job_type TEXT NOT NULL,
    dataset_id TEXT NOT NULL,
    ingest_engine TEXT NOT NULL DEFAULT 'ragflow',
    status TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    next_run_at TEXT NOT NULL,
    last_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_jobs_next ON ingest_jobs(status, next_run_at);

CREATE TABLE IF NOT EXISTS ingest_deadletters (
    dead_id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL,
    file_version_id TEXT NOT NULL,
    dataset_id TEXT NOT NULL,
    ingest_engine TEXT NOT NULL,
    job_type TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS document_index (
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL,
    ingest_engine TEXT NOT NULL,
    dataset_id TEXT NOT NULL,
    doc_id TEXT NOT NULL,
    file_version_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (tenant_id, space_id, ingest_engine, dataset_id, doc_id)
);
CREATE INDEX IF NOT EXISTS idx_docidx_fv ON document_index(file_version_id);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse_dt(val: str) -> datetime:
    if not val:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(val)
    except (ValueError, TypeError):
        return datetime.now(timezone.utc)


class SqliteMetadataRepository:
    """SQLite-backed metadata repository with the same interface as InMemoryMetadataRepository."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self._db_path = db_path or os.getenv("KB_METADATA_DB_PATH", "./data/kb_metadata.db")
        self._write_lock = threading.Lock()
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(_SCHEMA_SQL)
            conn.commit()
        finally:
            conn.close()
        LOGGER.info("sqlite metadata repo initialized: %s", self._db_path)

    # ---- FileRecord ----

    def _row_to_file(self, row: sqlite3.Row) -> FileRecord:
        return FileRecord(
            file_id=row["file_id"],
            tenant_id=row["tenant_id"],
            space_id=row["space_id"],
            folder_id=row["folder_id"] or None,
            original_name=row["original_name"],
            ext=row["ext"],
            size_bytes=row["size_bytes"],
            sha256=row["sha256"],
            storage_path=row["storage_path"],
            is_deleted=bool(row["is_deleted"]),
            created_by=row["created_by"] or None,
            created_at=_parse_dt(row["created_at"]),
            updated_at=_parse_dt(row["updated_at"]),
            tag_ids=json.loads(row["tag_ids_json"]) if row["tag_ids_json"] else [],
            attributes=json.loads(row["attributes_json"]) if row["attributes_json"] else {},
        )

    def find_file_by_sha(self, tenant_id: str, space_id: str, sha256: str) -> Optional[FileRecord]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM files WHERE tenant_id=? AND space_id=? AND sha256=? AND is_deleted=0 LIMIT 1",
                (tenant_id, space_id, sha256),
            ).fetchone()
            return self._row_to_file(row) if row else None
        finally:
            conn.close()

    def list_names_in_folder(self, tenant_id: str, space_id: str, folder_id: Optional[str]) -> List[str]:
        conn = self._connect()
        try:
            if folder_id:
                rows = conn.execute(
                    "SELECT original_name FROM files WHERE tenant_id=? AND space_id=? AND folder_id=? AND is_deleted=0",
                    (tenant_id, space_id, folder_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT original_name FROM files WHERE tenant_id=? AND space_id=? AND folder_id IS NULL AND is_deleted=0",
                    (tenant_id, space_id),
                ).fetchall()
            return [r["original_name"] for r in rows]
        finally:
            conn.close()

    def create_file_record(
        self, *, tenant_id: str, space_id: str, file_id: str, folder_id: Optional[str],
        original_name: str, ext: str, size_bytes: int, sha256: str, storage_path: str,
        created_by: Optional[str], tag_ids: List[str], attributes: Dict[str, str],
    ) -> FileRecord:
        now = _now_iso()
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO files (file_id, tenant_id, space_id, folder_id, original_name, ext,
                       size_bytes, sha256, storage_path, is_deleted, created_by, created_at, updated_at,
                       tag_ids_json, attributes_json)
                       VALUES (?,?,?,?,?,?,?,?,?,0,?,?,?,?,?)""",
                    (file_id, tenant_id, space_id, folder_id, original_name, ext,
                     size_bytes, sha256, storage_path, created_by, now, now,
                     json.dumps(tag_ids, ensure_ascii=False),
                     json.dumps(attributes, ensure_ascii=False)),
                )
                conn.commit()
            finally:
                conn.close()
        return FileRecord(
            file_id=file_id, tenant_id=tenant_id, space_id=space_id, folder_id=folder_id,
            original_name=original_name, ext=ext, size_bytes=size_bytes, sha256=sha256,
            storage_path=storage_path, is_deleted=False, created_by=created_by,
            created_at=_parse_dt(now), updated_at=_parse_dt(now), tag_ids=tag_ids, attributes=attributes,
        )

    def get_file(self, file_id: str) -> Optional[FileRecord]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM files WHERE file_id=?", (file_id,)).fetchone()
            return self._row_to_file(row) if row else None
        finally:
            conn.close()

    def update_file_attributes(self, file_id: str, *, attributes: Dict[str, str], mode: str = "replace") -> Optional[FileRecord]:
        with self._write_lock:
            conn = self._connect()
            try:
                row = conn.execute("SELECT * FROM files WHERE file_id=?", (file_id,)).fetchone()
                if not row:
                    return None
                if mode == "merge":
                    existing = json.loads(row["attributes_json"]) if row["attributes_json"] else {}
                    existing.update(attributes)
                    new_attrs = existing
                else:
                    new_attrs = dict(attributes)
                now = _now_iso()
                conn.execute(
                    "UPDATE files SET attributes_json=?, updated_at=? WHERE file_id=?",
                    (json.dumps(new_attrs, ensure_ascii=False), now, file_id),
                )
                conn.commit()
                row2 = conn.execute("SELECT * FROM files WHERE file_id=?", (file_id,)).fetchone()
                return self._row_to_file(row2) if row2 else None
            finally:
                conn.close()

    def soft_delete_file(self, file_id: str) -> bool:
        """Mark a file as deleted (soft delete)."""
        with self._write_lock:
            conn = self._connect()
            try:
                now = _now_iso()
                cur = conn.execute(
                    "UPDATE files SET is_deleted=1, updated_at=? WHERE file_id=? AND is_deleted=0",
                    (now, file_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    # ---- FileVersionRecord ----

    def _row_to_version(self, row: sqlite3.Row) -> FileVersionRecord:
        return FileVersionRecord(
            file_version_id=row["file_version_id"],
            tenant_id=row["tenant_id"],
            space_id=row["space_id"],
            file_id=row["file_id"],
            version=row["version"],
            dataset_id=row["dataset_id"],
            sha256=row["sha256"],
            storage_path=row["storage_path"],
            ingest_engine=row["ingest_engine"],
            status=row["status"],
            error=row["error"],
            lifecycle_status=row["lifecycle_status"],
            replaces_file_version_id=row["replaces_file_version_id"],
            superseded_by_file_version_id=row["superseded_by_file_version_id"],
            canonical_doc_id=row["canonical_doc_id"],
            created_at=_parse_dt(row["created_at"]),
            updated_at=_parse_dt(row["updated_at"]),
        )

    def get_file_version(self, file_version_id: str) -> Optional[FileVersionRecord]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM file_versions WHERE file_version_id=?", (file_version_id,)).fetchone()
            return self._row_to_version(row) if row else None
        finally:
            conn.close()

    def list_file_versions(self, file_id: str) -> List[FileVersionRecord]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM file_versions WHERE file_id=? ORDER BY version", (file_id,)).fetchall()
            return [self._row_to_version(r) for r in rows]
        finally:
            conn.close()

    def next_version(self, file_id: str) -> int:
        conn = self._connect()
        try:
            row = conn.execute("SELECT MAX(version) AS mx FROM file_versions WHERE file_id=?", (file_id,)).fetchone()
            return (row["mx"] or 0) + 1
        finally:
            conn.close()

    def create_file_version(
        self, *, tenant_id: str, space_id: str, file_id: str, dataset_id: str,
        sha256: str, storage_path: str, ingest_engine: str, status: str,
        lifecycle_status: str = "active", replaces_file_version_id: Optional[str] = None,
    ) -> FileVersionRecord:
        now = _now_iso()
        fv_id = uuid.uuid4().hex
        version = self.next_version(file_id)
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO file_versions (file_version_id, tenant_id, space_id, file_id, version,
                       dataset_id, sha256, storage_path, ingest_engine, status, error, lifecycle_status,
                       replaces_file_version_id, superseded_by_file_version_id, canonical_doc_id,
                       created_at, updated_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,NULL,?,?,NULL,NULL,?,?)""",
                    (fv_id, tenant_id, space_id, file_id, version, dataset_id, sha256,
                     storage_path, ingest_engine, status, lifecycle_status or "active",
                     replaces_file_version_id, now, now),
                )
                if replaces_file_version_id:
                    conn.execute(
                        "UPDATE file_versions SET lifecycle_status='superseded', superseded_by_file_version_id=?, updated_at=? WHERE file_version_id=?",
                        (fv_id, now, replaces_file_version_id),
                    )
                conn.commit()
            finally:
                conn.close()
        return FileVersionRecord(
            file_version_id=fv_id, tenant_id=tenant_id, space_id=space_id, file_id=file_id,
            version=version, dataset_id=dataset_id, sha256=sha256, storage_path=storage_path,
            ingest_engine=ingest_engine, status=status, error=None,
            lifecycle_status=lifecycle_status or "active",
            replaces_file_version_id=replaces_file_version_id,
            superseded_by_file_version_id=None, canonical_doc_id=None,
            created_at=_parse_dt(now), updated_at=_parse_dt(now),
        )

    def update_file_version_status(self, file_version_id: str, status: str, error: Optional[str] = None) -> None:
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE file_versions SET status=?, error=?, updated_at=? WHERE file_version_id=?",
                    (status, error, _now_iso(), file_version_id),
                )
                conn.commit()
            finally:
                conn.close()

    def mark_versions_deleted(self, file_id: str) -> int:
        """Mark all versions of a file as DELETED."""
        with self._write_lock:
            conn = self._connect()
            try:
                now = _now_iso()
                cur = conn.execute(
                    "UPDATE file_versions SET lifecycle_status='deleted', status='DELETED', updated_at=? WHERE file_id=?",
                    (now, file_id),
                )
                conn.commit()
                return cur.rowcount
            finally:
                conn.close()

    # ---- IngestJobRecord ----

    def _row_to_job(self, row: sqlite3.Row) -> IngestJobRecord:
        return IngestJobRecord(
            job_id=row["job_id"],
            tenant_id=row["tenant_id"],
            space_id=row["space_id"],
            file_version_id=row["file_version_id"],
            job_type=row["job_type"],
            dataset_id=row["dataset_id"],
            ingest_engine=row["ingest_engine"],
            status=row["status"],
            attempts=row["attempts"],
            next_run_at=_parse_dt(row["next_run_at"]),
            last_error=row["last_error"],
            created_at=_parse_dt(row["created_at"]),
            updated_at=_parse_dt(row["updated_at"]),
        )

    def get_job(self, job_id: str) -> Optional[IngestJobRecord]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM ingest_jobs WHERE job_id=?", (job_id,)).fetchone()
            return self._row_to_job(row) if row else None
        finally:
            conn.close()

    def enqueue_ingest_job(
        self, *, tenant_id: str, space_id: str, file_version_id: str,
        job_type: str, dataset_id: str, ingest_engine: str,
    ) -> IngestJobRecord:
        now = _now_iso()
        job_id = uuid.uuid4().hex
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO ingest_jobs (job_id, tenant_id, space_id, file_version_id,
                       job_type, dataset_id, ingest_engine, status, attempts, next_run_at,
                       last_error, created_at, updated_at)
                       VALUES (?,?,?,?,?,?,?,'PENDING',0,?,NULL,?,?)""",
                    (job_id, tenant_id, space_id, file_version_id, job_type, dataset_id,
                     ingest_engine, now, now, now),
                )
                conn.commit()
            finally:
                conn.close()
        return IngestJobRecord(
            job_id=job_id, tenant_id=tenant_id, space_id=space_id,
            file_version_id=file_version_id, job_type=job_type, dataset_id=dataset_id,
            ingest_engine=ingest_engine, status="PENDING", attempts=0,
            next_run_at=_parse_dt(now), last_error=None,
            created_at=_parse_dt(now), updated_at=_parse_dt(now),
        )

    def claim_next_job(self) -> Optional[IngestJobRecord]:
        now = _now_iso()
        with self._write_lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    """SELECT * FROM ingest_jobs
                       WHERE status IN ('PENDING','RETRYING') AND next_run_at <= ?
                       ORDER BY created_at ASC LIMIT 1""",
                    (now,),
                ).fetchone()
                if not row:
                    return None
                conn.execute(
                    "UPDATE ingest_jobs SET status='RUNNING', updated_at=? WHERE job_id=?",
                    (now, row["job_id"]),
                )
                conn.commit()
                row2 = conn.execute("SELECT * FROM ingest_jobs WHERE job_id=?", (row["job_id"],)).fetchone()
                return self._row_to_job(row2) if row2 else None
            finally:
                conn.close()

    def update_job_status(self, job_id: str, status: str, error: Optional[str] = None) -> None:
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE ingest_jobs SET status=?, last_error=?, updated_at=? WHERE job_id=?",
                    (status, error, _now_iso(), job_id),
                )
                conn.commit()
            finally:
                conn.close()

    def record_job_retry(self, job_id: str, *, error: str, next_run_at: datetime) -> None:
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """UPDATE ingest_jobs SET status='RETRYING', attempts=attempts+1,
                       last_error=?, next_run_at=?, updated_at=? WHERE job_id=?""",
                    (error, next_run_at.isoformat(), _now_iso(), job_id),
                )
                conn.commit()
            finally:
                conn.close()

    def record_job_dead(self, job_id: str, *, error: str) -> None:
        now = _now_iso()
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE ingest_jobs SET status='DEAD', attempts=attempts+1, last_error=?, updated_at=? WHERE job_id=?",
                    (error, now, job_id),
                )
                row = conn.execute("SELECT * FROM ingest_jobs WHERE job_id=?", (job_id,)).fetchone()
                if row:
                    dead_id = uuid.uuid4().hex
                    conn.execute(
                        """INSERT INTO ingest_deadletters (dead_id, job_id, tenant_id, space_id,
                           file_version_id, dataset_id, ingest_engine, job_type, attempts,
                           last_error, created_at, updated_at)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (dead_id, row["job_id"], row["tenant_id"], row["space_id"],
                         row["file_version_id"], row["dataset_id"], row["ingest_engine"],
                         row["job_type"], row["attempts"], error, now, now),
                    )
                conn.commit()
            finally:
                conn.close()

    def list_deadletters(self) -> List[IngestDeadLetterRecord]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM ingest_deadletters ORDER BY created_at DESC").fetchall()
            return [
                IngestDeadLetterRecord(
                    dead_id=r["dead_id"], job_id=r["job_id"], tenant_id=r["tenant_id"],
                    space_id=r["space_id"], file_version_id=r["file_version_id"],
                    dataset_id=r["dataset_id"], ingest_engine=r["ingest_engine"],
                    job_type=r["job_type"], attempts=r["attempts"], last_error=r["last_error"],
                    created_at=_parse_dt(r["created_at"]), updated_at=_parse_dt(r["updated_at"]),
                )
                for r in rows
            ]
        finally:
            conn.close()

    def get_latest_job_for_version(self, file_version_id: str) -> Optional[IngestJobRecord]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM ingest_jobs WHERE file_version_id=? ORDER BY created_at DESC LIMIT 1",
                (file_version_id,),
            ).fetchone()
            return self._row_to_job(row) if row else None
        finally:
            conn.close()

    # ---- DocumentIndex ----

    def record_document_index(
        self, *, tenant_id: str, space_id: str, ingest_engine: str,
        dataset_id: str, doc_id: str, file_version_id: str,
    ) -> None:
        if not (tenant_id and space_id and ingest_engine and dataset_id and doc_id and file_version_id):
            return
        now = _now_iso()
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT OR REPLACE INTO document_index
                       (tenant_id, space_id, ingest_engine, dataset_id, doc_id, file_version_id, created_at)
                       VALUES (?,?,?,?,?,?,?)""",
                    (tenant_id, space_id, ingest_engine, dataset_id, doc_id, file_version_id, now),
                )
                conn.execute(
                    """UPDATE file_versions SET canonical_doc_id=?, updated_at=?
                       WHERE file_version_id=? AND canonical_doc_id IS NULL""",
                    (doc_id, now, file_version_id),
                )
                conn.commit()
            finally:
                conn.close()

    def get_file_by_document(
        self, *, tenant_id: str, space_id: str, ingest_engine: str,
        dataset_id: str, doc_id: str,
    ) -> Optional[FileRecord]:
        conn = self._connect()
        try:
            row = conn.execute(
                """SELECT di.file_version_id FROM document_index di
                   WHERE di.tenant_id=? AND di.space_id=? AND di.ingest_engine=?
                     AND di.dataset_id=? AND di.doc_id=?""",
                (tenant_id, space_id, ingest_engine, dataset_id, doc_id),
            ).fetchone()
            if not row:
                return None
            fv = conn.execute("SELECT file_id FROM file_versions WHERE file_version_id=?", (row["file_version_id"],)).fetchone()
            if not fv:
                return None
            fr = conn.execute("SELECT * FROM files WHERE file_id=?", (fv["file_id"],)).fetchone()
            return self._row_to_file(fr) if fr else None
        finally:
            conn.close()

    def list_document_ids_for_file(self, file_id: str) -> List[Tuple[str, str, str]]:
        """Return (dataset_id, doc_id, ingest_engine) tuples for all versions of a file."""
        conn = self._connect()
        try:
            rows = conn.execute(
                """SELECT di.dataset_id, di.doc_id, di.ingest_engine
                   FROM document_index di
                   JOIN file_versions fv ON di.file_version_id = fv.file_version_id
                   WHERE fv.file_id = ?""",
                (file_id,),
            ).fetchall()
            return [(r["dataset_id"], r["doc_id"], r["ingest_engine"]) for r in rows]
        finally:
            conn.close()

    def delete_document_index_for_file(self, file_id: str) -> int:
        """Remove document index entries for all versions of a file."""
        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    """DELETE FROM document_index WHERE file_version_id IN
                       (SELECT file_version_id FROM file_versions WHERE file_id=?)""",
                    (file_id,),
                )
                conn.commit()
                return cur.rowcount
            finally:
                conn.close()

    # ---- Health check ----

    def health_check(self) -> bool:
        conn = self._connect()
        try:
            conn.execute("SELECT 1").fetchone()
            return True
        except Exception as exc:
            raise RuntimeError(f"sqlite health check failed: {exc}") from exc
        finally:
            conn.close()
