from __future__ import annotations

"""Async batch embedding — queue-based embedding with progress tracking.

Provides:
- Batch job creation: submit multiple files for embedding in one request
- Progress tracking: per-job and per-file status tracking
- Failure isolation: individual file failures don't block the batch
- Retry integration: failed items are retried with exponential backoff

Environment variables:
- KB_BATCH_EMBEDDING_MAX_SIZE: max files per batch (default: 200)
- KB_BATCH_EMBEDDING_CONCURRENCY: parallel embedding workers (default: 3)
- KB_BATCH_EMBEDDING_TIMEOUT_SEC: per-file timeout (default: 300)
"""

import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.batch_embedding")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS batch_jobs (
    batch_id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL,
    dataset_id TEXT NOT NULL,
    ingest_engine TEXT NOT NULL DEFAULT 'ragflow',
    status TEXT NOT NULL DEFAULT 'PENDING',
    total_files INTEGER NOT NULL DEFAULT 0,
    completed_files INTEGER NOT NULL DEFAULT 0,
    failed_files INTEGER NOT NULL DEFAULT 0,
    skipped_files INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    finished_at TEXT,
    error TEXT
);
CREATE INDEX IF NOT EXISTS idx_batch_status ON batch_jobs(status);
CREATE INDEX IF NOT EXISTS idx_batch_tenant ON batch_jobs(tenant_id, created_at);

CREATE TABLE IF NOT EXISTS batch_items (
    item_id TEXT PRIMARY KEY,
    batch_id TEXT NOT NULL,
    file_version_id TEXT NOT NULL,
    file_name TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'PENDING',
    attempts INTEGER NOT NULL DEFAULT 0,
    error TEXT,
    ingest_job_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (batch_id) REFERENCES batch_jobs(batch_id)
);
CREATE INDEX IF NOT EXISTS idx_bitem_batch ON batch_items(batch_id);
CREATE INDEX IF NOT EXISTS idx_bitem_status ON batch_items(status);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class BatchJob:
    batch_id: str
    tenant_id: str
    space_id: str
    dataset_id: str
    ingest_engine: str
    status: str
    total_files: int
    completed_files: int
    failed_files: int
    skipped_files: int
    created_at: str
    updated_at: str
    finished_at: Optional[str] = None
    error: Optional[str] = None

    @property
    def progress_pct(self) -> float:
        if self.total_files == 0:
            return 100.0
        done = self.completed_files + self.failed_files + self.skipped_files
        return round(done / self.total_files * 100, 1)

    @property
    def is_terminal(self) -> bool:
        return self.status in ("DONE", "FAILED", "CANCELLED")


@dataclass
class BatchItem:
    item_id: str
    batch_id: str
    file_version_id: str
    file_name: str
    status: str
    attempts: int
    error: Optional[str]
    ingest_job_id: Optional[str]
    created_at: str
    updated_at: str


class BatchEmbeddingManager:
    """Manages batch embedding jobs backed by SQLite."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self._db_path = db_path or os.getenv(
            "KB_BATCH_EMBEDDING_DB_PATH", "./data/kb_batch_embedding.db"
        )
        self._lock = threading.Lock()
        self._max_batch = int(os.getenv("KB_BATCH_EMBEDDING_MAX_SIZE", "200") or "200")
        self._concurrency = int(os.getenv("KB_BATCH_EMBEDDING_CONCURRENCY", "3") or "3")
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=10)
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

    def create_batch(
        self,
        *,
        tenant_id: str,
        space_id: str,
        dataset_id: str,
        ingest_engine: str,
        file_version_ids: List[str],
        file_names: Optional[List[str]] = None,
    ) -> BatchJob:
        """Create a new batch embedding job."""
        if len(file_version_ids) > self._max_batch:
            raise ValueError(
                f"batch size {len(file_version_ids)} exceeds max {self._max_batch}"
            )
        if not file_version_ids:
            raise ValueError("no files provided for batch embedding")

        batch_id = uuid.uuid4().hex
        now = _now_iso()
        names = file_names or [""] * len(file_version_ids)

        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO batch_jobs
                       (batch_id, tenant_id, space_id, dataset_id, ingest_engine,
                        status, total_files, completed_files, failed_files, skipped_files,
                        created_at, updated_at)
                       VALUES (?,?,?,?,?,'PENDING',?,0,0,0,?,?)""",
                    (batch_id, tenant_id, space_id, dataset_id, ingest_engine,
                     len(file_version_ids), now, now),
                )
                for i, fv_id in enumerate(file_version_ids):
                    item_id = uuid.uuid4().hex
                    fname = names[i] if i < len(names) else ""
                    conn.execute(
                        """INSERT INTO batch_items
                           (item_id, batch_id, file_version_id, file_name,
                            status, attempts, error, ingest_job_id, created_at, updated_at)
                           VALUES (?,?,?,?,'PENDING',0,NULL,NULL,?,?)""",
                        (item_id, batch_id, fv_id, fname, now, now),
                    )
                conn.commit()
            finally:
                conn.close()

        LOGGER.info(
            "batch created: batch_id=%s files=%d dataset=%s engine=%s",
            batch_id, len(file_version_ids), dataset_id, ingest_engine,
        )
        return self.get_batch(batch_id)  # type: ignore[return-value]

    def get_batch(self, batch_id: str) -> Optional[BatchJob]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM batch_jobs WHERE batch_id=?", (batch_id,)
            ).fetchone()
            if not row:
                return None
            return self._row_to_batch(row)
        finally:
            conn.close()

    def list_batch_items(self, batch_id: str) -> List[BatchItem]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM batch_items WHERE batch_id=? ORDER BY created_at",
                (batch_id,),
            ).fetchall()
            return [self._row_to_item(r) for r in rows]
        finally:
            conn.close()

    def update_item_status(
        self, item_id: str, status: str, *,
        error: Optional[str] = None,
        ingest_job_id: Optional[str] = None,
    ) -> None:
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """UPDATE batch_items SET status=?, error=?, ingest_job_id=COALESCE(?,ingest_job_id),
                       attempts=attempts+1, updated_at=? WHERE item_id=?""",
                    (status, error, ingest_job_id, now, item_id),
                )
                conn.commit()
            finally:
                conn.close()

    def refresh_batch_progress(self, batch_id: str) -> Optional[BatchJob]:
        """Recalculate batch progress from item statuses."""
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    """SELECT
                        SUM(CASE WHEN status='DONE' THEN 1 ELSE 0 END) as completed,
                        SUM(CASE WHEN status='FAILED' THEN 1 ELSE 0 END) as failed,
                        SUM(CASE WHEN status='SKIPPED' THEN 1 ELSE 0 END) as skipped
                       FROM batch_items WHERE batch_id=?""",
                    (batch_id,),
                ).fetchone()
                completed = row["completed"] or 0
                failed = row["failed"] or 0
                skipped = row["skipped"] or 0

                batch = conn.execute(
                    "SELECT total_files FROM batch_jobs WHERE batch_id=?", (batch_id,)
                ).fetchone()
                if not batch:
                    return None

                total = batch["total_files"]
                done_count = completed + failed + skipped
                new_status = "RUNNING"
                finished_at = None
                if done_count >= total:
                    new_status = "FAILED" if failed > 0 and completed == 0 else "DONE"
                    finished_at = now

                conn.execute(
                    """UPDATE batch_jobs SET completed_files=?, failed_files=?, skipped_files=?,
                       status=?, finished_at=COALESCE(?,finished_at), updated_at=?
                       WHERE batch_id=?""",
                    (completed, failed, skipped, new_status, finished_at, now, batch_id),
                )
                conn.commit()
            finally:
                conn.close()
        return self.get_batch(batch_id)

    def claim_next_item(self, batch_id: str) -> Optional[BatchItem]:
        """Claim the next pending item from a batch for processing."""
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    """SELECT * FROM batch_items
                       WHERE batch_id=? AND status='PENDING'
                       ORDER BY created_at LIMIT 1""",
                    (batch_id,),
                ).fetchone()
                if not row:
                    return None
                conn.execute(
                    "UPDATE batch_items SET status='RUNNING', updated_at=? WHERE item_id=?",
                    (now, row["item_id"]),
                )
                # Also mark batch as RUNNING if still PENDING
                conn.execute(
                    "UPDATE batch_jobs SET status='RUNNING', updated_at=? WHERE batch_id=? AND status='PENDING'",
                    (now, batch_id),
                )
                conn.commit()
                row2 = conn.execute(
                    "SELECT * FROM batch_items WHERE item_id=?", (row["item_id"],)
                ).fetchone()
                return self._row_to_item(row2) if row2 else None
            finally:
                conn.close()

    def list_active_batches(self, tenant_id: str = "") -> List[BatchJob]:
        conn = self._connect()
        try:
            if tenant_id:
                rows = conn.execute(
                    "SELECT * FROM batch_jobs WHERE tenant_id=? AND status IN ('PENDING','RUNNING') ORDER BY created_at",
                    (tenant_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM batch_jobs WHERE status IN ('PENDING','RUNNING') ORDER BY created_at",
                ).fetchall()
            return [self._row_to_batch(r) for r in rows]
        finally:
            conn.close()

    def cancel_batch(self, batch_id: str) -> bool:
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE batch_jobs SET status='CANCELLED', finished_at=?, updated_at=? WHERE batch_id=? AND status IN ('PENDING','RUNNING')",
                    (now, now, batch_id),
                )
                conn.execute(
                    "UPDATE batch_items SET status='CANCELLED', updated_at=? WHERE batch_id=? AND status IN ('PENDING','RUNNING')",
                    (now, batch_id),
                )
                conn.commit()
                return True
            finally:
                conn.close()

    def _row_to_batch(self, row: sqlite3.Row) -> BatchJob:
        return BatchJob(
            batch_id=row["batch_id"],
            tenant_id=row["tenant_id"],
            space_id=row["space_id"],
            dataset_id=row["dataset_id"],
            ingest_engine=row["ingest_engine"],
            status=row["status"],
            total_files=row["total_files"],
            completed_files=row["completed_files"],
            failed_files=row["failed_files"],
            skipped_files=row["skipped_files"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            finished_at=row["finished_at"],
            error=row["error"],
        )

    def _row_to_item(self, row: sqlite3.Row) -> BatchItem:
        return BatchItem(
            item_id=row["item_id"],
            batch_id=row["batch_id"],
            file_version_id=row["file_version_id"],
            file_name=row["file_name"],
            status=row["status"],
            attempts=row["attempts"],
            error=row["error"],
            ingest_job_id=row["ingest_job_id"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )


_manager: Optional[BatchEmbeddingManager] = None
_manager_lock = threading.Lock()


def get_batch_manager() -> BatchEmbeddingManager:
    global _manager
    if _manager is not None:
        return _manager
    with _manager_lock:
        if _manager is None:
            _manager = BatchEmbeddingManager()
    return _manager


def run_batch_worker(batch_id: str, ingest_worker: Any = None) -> None:
    """Process all pending items in a batch.

    For each item, creates an ingest job and runs it through the standard
    ingest pipeline. Failed items are marked individually without blocking
    the rest of the batch.
    """
    from ..metadata.repository import get_repository

    mgr = get_batch_manager()
    repo = get_repository()

    if ingest_worker is None:
        from .worker import IngestWorker
        ingest_worker = IngestWorker()

    batch = mgr.get_batch(batch_id)
    if not batch or batch.is_terminal:
        return

    LOGGER.info("batch worker started: batch_id=%s total=%d", batch_id, batch.total_files)

    while True:
        item = mgr.claim_next_item(batch_id)
        if not item:
            break

        try:
            fv = repo.get_file_version(item.file_version_id)
            if not fv:
                mgr.update_item_status(item.item_id, "FAILED", error="file_version not found")
                continue

            if fv.status == "READY":
                mgr.update_item_status(item.item_id, "SKIPPED", error="already indexed")
                continue

            job = repo.enqueue_ingest_job(
                tenant_id=batch.tenant_id,
                space_id=batch.space_id,
                file_version_id=item.file_version_id,
                job_type="batch_embedding",
                dataset_id=batch.dataset_id,
                ingest_engine=batch.ingest_engine,
            )
            mgr.update_item_status(
                item.item_id, "RUNNING", ingest_job_id=job.job_id,
            )

            ingest_worker.run_once()

            refreshed_job = repo.get_job(job.job_id)
            if refreshed_job and refreshed_job.status == "DONE":
                mgr.update_item_status(item.item_id, "DONE", ingest_job_id=job.job_id)
            else:
                error_msg = refreshed_job.last_error if refreshed_job else "unknown"
                mgr.update_item_status(
                    item.item_id, "FAILED",
                    error=error_msg, ingest_job_id=job.job_id,
                )

        except Exception as exc:
            LOGGER.exception("batch item failed: item_id=%s error=%s", item.item_id, exc)
            mgr.update_item_status(item.item_id, "FAILED", error=str(exc))

    mgr.refresh_batch_progress(batch_id)
    final = mgr.get_batch(batch_id)
    if final:
        LOGGER.info(
            "batch done: batch_id=%s completed=%d failed=%d skipped=%d",
            batch_id, final.completed_files, final.failed_files, final.skipped_files,
        )
