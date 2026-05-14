from __future__ import annotations

"""元数据仓库（内存骨架）。

职责：
- 管理文件/版本/入库任务的状态与索引，提供仓库接口

生产化要点：
- 需落地到持久化数据库，支持事务、并发与索引优化

TODO：
- 完成 SQLite/Postgres 实现与迁移脚本
- 多租户权限模型与审计字段扩展
- 删除合规记录（软删/保留期/审计）
- 召回评测结果存储与回放
"""

import json
import os
import threading
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class FileRecord:
    file_id: str
    tenant_id: str
    space_id: str
    folder_id: Optional[str]
    original_name: str
    ext: str
    size_bytes: int
    sha256: str
    storage_path: str
    is_deleted: bool
    created_by: Optional[str]
    created_at: datetime
    updated_at: datetime
    tag_ids: List[str] = field(default_factory=list)
    attributes: Dict[str, str] = field(default_factory=dict)


@dataclass
class FileVersionRecord:
    file_version_id: str
    tenant_id: str
    space_id: str
    file_id: str
    version: int
    dataset_id: str
    sha256: str
    storage_path: str
    ingest_engine: str
    status: str
    error: Optional[str]
    lifecycle_status: str
    replaces_file_version_id: Optional[str]
    superseded_by_file_version_id: Optional[str]
    canonical_doc_id: Optional[str]
    created_at: datetime
    updated_at: datetime


@dataclass
class IngestJobRecord:
    job_id: str
    tenant_id: str
    space_id: str
    file_version_id: str
    job_type: str
    dataset_id: str
    ingest_engine: str
    status: str
    attempts: int
    next_run_at: datetime
    last_error: Optional[str]
    created_at: datetime
    updated_at: datetime


@dataclass
class IngestDeadLetterRecord:
    dead_id: str
    job_id: str
    tenant_id: str
    space_id: str
    file_version_id: str
    dataset_id: str
    ingest_engine: str
    job_type: str
    attempts: int
    last_error: Optional[str]
    created_at: datetime
    updated_at: datetime


@dataclass
class DocumentIndexRecord:
    tenant_id: str
    space_id: str
    ingest_engine: str
    dataset_id: str
    doc_id: str
    file_version_id: str
    created_at: datetime


class InMemoryMetadataRepository:
    """设计阶段骨架：内存实现的 Metadata Repository。

    TODO：
    - 引入持久化存储与事务一致性
    - 支持分页查询与审计字段扩展
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._files: Dict[str, FileRecord] = {}
        self._file_versions: Dict[str, FileVersionRecord] = {}
        self._jobs: Dict[str, IngestJobRecord] = {}
        self._deadletters: Dict[str, IngestDeadLetterRecord] = {}
        self._document_index: Dict[Tuple[str, str, str, str, str], DocumentIndexRecord] = {}
        self._persist_path = Path(os.getenv("KB_METADATA_REPO_PATH", "./data/kb_metadata_repo.json")).expanduser()
        self._load_from_disk()

    def _serialize(self) -> Dict[str, object]:
        def _dump_map(source: Dict[str, object]) -> Dict[str, object]:
            out: Dict[str, object] = {}
            for key, value in source.items():
                payload = asdict(value)  # type: ignore[arg-type]
                for field_name, field_value in list(payload.items()):
                    if isinstance(field_value, datetime):
                        payload[field_name] = field_value.isoformat()
                out[str(key)] = payload
            return out

        return {
            "files": _dump_map(self._files),
            "file_versions": _dump_map(self._file_versions),
            "jobs": _dump_map(self._jobs),
            "deadletters": _dump_map(self._deadletters),
            "document_index": _dump_map({"|".join(key): value for key, value in self._document_index.items()}),
        }

    def _load_from_disk(self) -> None:
        if not self._persist_path.exists():
            return
        try:
            payload = json.loads(self._persist_path.read_text(encoding="utf-8"))
        except Exception:
            return
        if not isinstance(payload, dict):
            return

        def _dt(name: str, obj: Dict[str, object]) -> datetime:
            raw = obj.get(name)
            if isinstance(raw, str) and raw.strip():
                try:
                    return datetime.fromisoformat(raw)
                except ValueError:
                    pass
            return datetime.now(timezone.utc)

        files = payload.get("files") if isinstance(payload.get("files"), dict) else {}
        for file_id, raw in files.items():
            if isinstance(raw, dict):
                self._files[str(file_id)] = FileRecord(
                    file_id=str(raw.get("file_id") or file_id),
                    tenant_id=str(raw.get("tenant_id") or ""),
                    space_id=str(raw.get("space_id") or ""),
                    folder_id=str(raw.get("folder_id") or "") or None,
                    original_name=str(raw.get("original_name") or ""),
                    ext=str(raw.get("ext") or ""),
                    size_bytes=int(raw.get("size_bytes") or 0),
                    sha256=str(raw.get("sha256") or ""),
                    storage_path=str(raw.get("storage_path") or ""),
                    is_deleted=bool(raw.get("is_deleted")),
                    created_by=str(raw.get("created_by") or "") or None,
                    created_at=_dt("created_at", raw),
                    updated_at=_dt("updated_at", raw),
                    tag_ids=[str(x) for x in (raw.get("tag_ids") or []) if str(x)],
                    attributes={str(k): str(v) for k, v in (raw.get("attributes") or {}).items()} if isinstance(raw.get("attributes"), dict) else {},
                )

        file_versions = payload.get("file_versions") if isinstance(payload.get("file_versions"), dict) else {}
        for version_id, raw in file_versions.items():
            if isinstance(raw, dict):
                self._file_versions[str(version_id)] = FileVersionRecord(
                    file_version_id=str(raw.get("file_version_id") or version_id),
                    tenant_id=str(raw.get("tenant_id") or ""),
                    space_id=str(raw.get("space_id") or ""),
                    file_id=str(raw.get("file_id") or ""),
                    version=int(raw.get("version") or 1),
                    dataset_id=str(raw.get("dataset_id") or ""),
                    sha256=str(raw.get("sha256") or ""),
                    storage_path=str(raw.get("storage_path") or ""),
                    ingest_engine=str(raw.get("ingest_engine") or ""),
                    status=str(raw.get("status") or ""),
                    error=str(raw.get("error") or "") or None,
                    lifecycle_status=str(raw.get("lifecycle_status") or "active"),
                    replaces_file_version_id=str(raw.get("replaces_file_version_id") or "") or None,
                    superseded_by_file_version_id=str(raw.get("superseded_by_file_version_id") or "") or None,
                    canonical_doc_id=str(raw.get("canonical_doc_id") or "") or None,
                    created_at=_dt("created_at", raw),
                    updated_at=_dt("updated_at", raw),
                )

        jobs = payload.get("jobs") if isinstance(payload.get("jobs"), dict) else {}
        for job_id, raw in jobs.items():
            if isinstance(raw, dict):
                self._jobs[str(job_id)] = IngestJobRecord(
                    job_id=str(raw.get("job_id") or job_id),
                    tenant_id=str(raw.get("tenant_id") or ""),
                    space_id=str(raw.get("space_id") or ""),
                    file_version_id=str(raw.get("file_version_id") or ""),
                    job_type=str(raw.get("job_type") or ""),
                    dataset_id=str(raw.get("dataset_id") or ""),
                    ingest_engine=str(raw.get("ingest_engine") or ""),
                    status=str(raw.get("status") or ""),
                    attempts=int(raw.get("attempts") or 0),
                    next_run_at=_dt("next_run_at", raw),
                    last_error=str(raw.get("last_error") or "") or None,
                    created_at=_dt("created_at", raw),
                    updated_at=_dt("updated_at", raw),
                )

        deadletters = payload.get("deadletters") if isinstance(payload.get("deadletters"), dict) else {}
        for dead_id, raw in deadletters.items():
            if isinstance(raw, dict):
                self._deadletters[str(dead_id)] = IngestDeadLetterRecord(
                    dead_id=str(raw.get("dead_id") or dead_id),
                    job_id=str(raw.get("job_id") or ""),
                    tenant_id=str(raw.get("tenant_id") or ""),
                    space_id=str(raw.get("space_id") or ""),
                    file_version_id=str(raw.get("file_version_id") or ""),
                    dataset_id=str(raw.get("dataset_id") or ""),
                    ingest_engine=str(raw.get("ingest_engine") or ""),
                    job_type=str(raw.get("job_type") or ""),
                    attempts=int(raw.get("attempts") or 0),
                    last_error=str(raw.get("last_error") or "") or None,
                    created_at=_dt("created_at", raw),
                    updated_at=_dt("updated_at", raw),
                )

        document_index = payload.get("document_index") if isinstance(payload.get("document_index"), dict) else {}
        for key, raw in document_index.items():
            if isinstance(raw, dict):
                tuple_key = tuple(str(x) for x in str(key).split("|", 4))
                if len(tuple_key) != 5:
                    continue
                self._document_index[tuple_key] = DocumentIndexRecord(
                    tenant_id=str(raw.get("tenant_id") or tuple_key[0]),
                    space_id=str(raw.get("space_id") or tuple_key[1]),
                    ingest_engine=str(raw.get("ingest_engine") or tuple_key[2]),
                    dataset_id=str(raw.get("dataset_id") or tuple_key[3]),
                    doc_id=str(raw.get("doc_id") or tuple_key[4]),
                    file_version_id=str(raw.get("file_version_id") or ""),
                    created_at=_dt("created_at", raw),
                )

    def _flush_locked(self) -> None:
        self._persist_path.parent.mkdir(parents=True, exist_ok=True)
        self._persist_path.write_text(json.dumps(self._serialize(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def find_file_by_sha(self, tenant_id: str, space_id: str, sha256: str) -> Optional[FileRecord]:
        with self._lock:
            for record in self._files.values():
                if (
                    record.tenant_id == tenant_id
                    and record.space_id == space_id
                    and record.sha256 == sha256
                    and not record.is_deleted
                ):
                    return record
        return None

    def list_names_in_folder(self, tenant_id: str, space_id: str, folder_id: Optional[str]) -> List[str]:
        with self._lock:
            return [
                r.original_name
                for r in self._files.values()
                if r.tenant_id == tenant_id and r.space_id == space_id and r.folder_id == folder_id and not r.is_deleted
            ]

    def create_file_record(
        self,
        *,
        tenant_id: str,
        space_id: str,
        file_id: str,
        folder_id: Optional[str],
        original_name: str,
        ext: str,
        size_bytes: int,
        sha256: str,
        storage_path: str,
        created_by: Optional[str],
        tag_ids: List[str],
        attributes: Dict[str, str],
    ) -> FileRecord:
        now = datetime.now(timezone.utc)
        record = FileRecord(
            file_id=file_id,
            tenant_id=tenant_id,
            space_id=space_id,
            folder_id=folder_id,
            original_name=original_name,
            ext=ext,
            size_bytes=size_bytes,
            sha256=sha256,
            storage_path=storage_path,
            is_deleted=False,
            created_by=created_by,
            created_at=now,
            updated_at=now,
            tag_ids=tag_ids,
            attributes=attributes,
        )
        with self._lock:
            self._files[file_id] = record
            self._flush_locked()
        return record

    def get_file(self, file_id: str) -> Optional[FileRecord]:
        with self._lock:
            return self._files.get(file_id)

    def update_file_attributes(
        self,
        file_id: str,
        *,
        attributes: Dict[str, str],
        mode: str = "replace",
    ) -> Optional[FileRecord]:
        with self._lock:
            record = self._files.get(file_id)
            if not record:
                return None
            if mode == "merge":
                merged = dict(record.attributes)
                merged.update(attributes)
                record.attributes = merged
            else:
                record.attributes = dict(attributes)
            record.updated_at = datetime.now(timezone.utc)
            self._flush_locked()
            return record

    def get_file_version(self, file_version_id: str) -> Optional[FileVersionRecord]:
        with self._lock:
            return self._file_versions.get(file_version_id)

    def get_job(self, job_id: str) -> Optional[IngestJobRecord]:
        with self._lock:
            return self._jobs.get(job_id)

    def list_file_versions(self, file_id: str) -> List[FileVersionRecord]:
        with self._lock:
            return [v for v in self._file_versions.values() if v.file_id == file_id]

    def next_version(self, file_id: str) -> int:
        versions = self.list_file_versions(file_id)
        if not versions:
            return 1
        return max(v.version for v in versions) + 1

    def create_file_version(
        self,
        *,
        tenant_id: str,
        space_id: str,
        file_id: str,
        dataset_id: str,
        sha256: str,
        storage_path: str,
        ingest_engine: str,
        status: str,
        lifecycle_status: str = "active",
        replaces_file_version_id: Optional[str] = None,
    ) -> FileVersionRecord:
        now = datetime.now(timezone.utc)
        version = self.next_version(file_id)
        record = FileVersionRecord(
            file_version_id=uuid.uuid4().hex,
            tenant_id=tenant_id,
            space_id=space_id,
            file_id=file_id,
            version=version,
            dataset_id=dataset_id,
            sha256=sha256,
            storage_path=storage_path,
            ingest_engine=ingest_engine,
            status=status,
            error=None,
            lifecycle_status=lifecycle_status or "active",
            replaces_file_version_id=replaces_file_version_id,
            superseded_by_file_version_id=None,
            canonical_doc_id=None,
            created_at=now,
            updated_at=now,
        )
        with self._lock:
            self._file_versions[record.file_version_id] = record
            if replaces_file_version_id:
                prev = self._file_versions.get(replaces_file_version_id)
                if prev:
                    prev.lifecycle_status = "superseded"
                    prev.superseded_by_file_version_id = record.file_version_id
                    prev.updated_at = now
            self._flush_locked()
        return record

    def update_file_version_status(self, file_version_id: str, status: str, error: Optional[str] = None) -> None:
        with self._lock:
            record = self._file_versions.get(file_version_id)
            if not record:
                return
            record.status = status
            record.error = error
            record.updated_at = datetime.now(timezone.utc)
            self._flush_locked()

    def enqueue_ingest_job(
        self,
        *,
        tenant_id: str,
        space_id: str,
        file_version_id: str,
        job_type: str,
        dataset_id: str,
        ingest_engine: str,
    ) -> IngestJobRecord:
        now = datetime.now(timezone.utc)
        record = IngestJobRecord(
            job_id=uuid.uuid4().hex,
            tenant_id=tenant_id,
            space_id=space_id,
            file_version_id=file_version_id,
            job_type=job_type,
            dataset_id=dataset_id,
            ingest_engine=ingest_engine,
            status="PENDING",
            attempts=0,
            next_run_at=now,
            last_error=None,
            created_at=now,
            updated_at=now,
        )
        with self._lock:
            self._jobs[record.job_id] = record
            self._flush_locked()
        return record

    def claim_next_job(self) -> Optional[IngestJobRecord]:
        now = datetime.now(timezone.utc)
        with self._lock:
            candidates = [
                j
                for j in self._jobs.values()
                if j.status in {"PENDING", "RETRYING"} and j.next_run_at <= now
            ]
            if not candidates:
                return None
            job = sorted(candidates, key=lambda x: x.created_at)[0]
            job.status = "RUNNING"
            job.updated_at = now
            self._flush_locked()
            return job

    def update_job_status(self, job_id: str, status: str, error: Optional[str] = None) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.status = status
            job.last_error = error
            job.updated_at = datetime.now(timezone.utc)
            self._flush_locked()

    def record_job_retry(self, job_id: str, *, error: str, next_run_at: datetime) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.attempts += 1
            job.status = "RETRYING"
            job.last_error = error
            job.next_run_at = next_run_at
            job.updated_at = datetime.now(timezone.utc)
            self._flush_locked()

    def record_job_dead(self, job_id: str, *, error: str) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.attempts += 1
            job.status = "DEAD"
            job.last_error = error
            job.updated_at = datetime.now(timezone.utc)
            now = datetime.now(timezone.utc)
            dead = IngestDeadLetterRecord(
                dead_id=uuid.uuid4().hex,
                job_id=job.job_id,
                tenant_id=job.tenant_id,
                space_id=job.space_id,
                file_version_id=job.file_version_id,
                dataset_id=job.dataset_id,
                ingest_engine=job.ingest_engine,
                job_type=job.job_type,
                attempts=job.attempts,
                last_error=job.last_error,
                created_at=now,
                updated_at=now,
            )
            self._deadletters[dead.dead_id] = dead
            self._flush_locked()

    def list_deadletters(self) -> List[IngestDeadLetterRecord]:
        with self._lock:
            return list(self._deadletters.values())

    def get_latest_job_for_version(self, file_version_id: str) -> Optional[IngestJobRecord]:
        with self._lock:
            candidates = [j for j in self._jobs.values() if j.file_version_id == file_version_id]
            if not candidates:
                return None
            return max(candidates, key=lambda x: x.created_at)

    def record_document_index(
        self,
        *,
        tenant_id: str,
        space_id: str,
        ingest_engine: str,
        dataset_id: str,
        doc_id: str,
        file_version_id: str,
    ) -> None:
        if not (tenant_id and space_id and ingest_engine and dataset_id and doc_id and file_version_id):
            return
        now = datetime.now(timezone.utc)
        key = (tenant_id, space_id, ingest_engine, dataset_id, doc_id)
        record = DocumentIndexRecord(
            tenant_id=tenant_id,
            space_id=space_id,
            ingest_engine=ingest_engine,
            dataset_id=dataset_id,
            doc_id=doc_id,
            file_version_id=file_version_id,
            created_at=now,
        )
        with self._lock:
            self._document_index[key] = record
            version = self._file_versions.get(file_version_id)
            if version and not version.canonical_doc_id:
                version.canonical_doc_id = doc_id
                version.updated_at = now
            self._flush_locked()

    def soft_delete_file(self, file_id: str) -> bool:
        """Mark a file as deleted (soft delete)."""
        with self._lock:
            record = self._files.get(file_id)
            if not record or record.is_deleted:
                return False
            record.is_deleted = True
            record.updated_at = datetime.now(timezone.utc)
            self._flush_locked()
            return True

    def mark_versions_deleted(self, file_id: str) -> int:
        """Mark all versions of a file as DELETED."""
        count = 0
        with self._lock:
            for v in self._file_versions.values():
                if v.file_id == file_id:
                    v.lifecycle_status = "deleted"
                    v.status = "DELETED"
                    v.updated_at = datetime.now(timezone.utc)
                    count += 1
            if count:
                self._flush_locked()
        return count

    def list_document_ids_for_file(self, file_id: str) -> list:
        """Return (dataset_id, doc_id, ingest_engine) tuples for all versions of a file."""
        result = []
        with self._lock:
            fv_ids = {v.file_version_id for v in self._file_versions.values() if v.file_id == file_id}
            for key, rec in self._document_index.items():
                if rec.file_version_id in fv_ids:
                    result.append((rec.dataset_id, rec.doc_id, rec.ingest_engine))
        return result

    def delete_document_index_for_file(self, file_id: str) -> int:
        """Remove document index entries for all versions of a file."""
        with self._lock:
            fv_ids = {v.file_version_id for v in self._file_versions.values() if v.file_id == file_id}
            to_delete = [key for key, rec in self._document_index.items() if rec.file_version_id in fv_ids]
            for key in to_delete:
                del self._document_index[key]
            if to_delete:
                self._flush_locked()
            return len(to_delete)

    def health_check(self) -> bool:
        """Verify repository is operational. Raises on failure."""
        with self._lock:
            _ = len(self._files)
        if self._persist_path.parent.exists():
            return True
        raise RuntimeError(f"metadata persist directory does not exist: {self._persist_path.parent}")

    def get_file_by_document(
        self,
        *,
        tenant_id: str,
        space_id: str,
        ingest_engine: str,
        dataset_id: str,
        doc_id: str,
    ) -> Optional[FileRecord]:
        key = (tenant_id, space_id, ingest_engine, dataset_id, doc_id)
        with self._lock:
            index = self._document_index.get(key)
            if not index:
                return None
            version = self._file_versions.get(index.file_version_id)
            if not version:
                return None
            return self._files.get(version.file_id)


_repo_instance: Optional[object] = None


def get_repository():  # type: ignore[return]
    """Return the metadata repository singleton.

    Uses SqliteMetadataRepository by default (persistent, production-safe).
    Set KB_METADATA_BACKEND=memory for legacy in-memory mode (testing only).
    """
    global _repo_instance
    if _repo_instance is None:
        backend = (os.getenv("KB_METADATA_BACKEND", "sqlite") or "sqlite").strip().lower()
        if backend == "memory":
            _repo_instance = InMemoryMetadataRepository()
        else:
            from .sqlite_repository import SqliteMetadataRepository
            _repo_instance = SqliteMetadataRepository()
    return _repo_instance
