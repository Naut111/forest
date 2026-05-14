from __future__ import annotations

"""文件相关 API（上传/查询/重入库）。

职责：
- 接收文件上传，完成本地存储（写入文件系统）与元数据入库，提供文件详情与重入库入口

生产化要点：
- 鉴权与权限校验、幂等键、限流与大文件分片上传

TODO：
- 支持断点续传与批量操作（批量上传/删除/重入库）
- 删除能力（软删 + Ragflow/UltraRAG 侧清理 + 审计记录）
- 多租户权限校验与操作审计（上传/重入库/删除）
"""

import json
import os
import uuid
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import APIRouter, File, Form, Header, HTTPException, UploadFile

from ..core.audit import audit_event
from ..core.quota import get_quota_manager
from ..metadata.repository import get_repository
from ..metadata.schemas import (
    BatchDeleteItemResult,
    BatchDeleteRequest,
    BatchDeleteResponse,
    BatchReingestItemResult,
    BatchReingestRequest,
    BatchReingestResponse,
    DeleteResponse,
    FileAttributesRequest,
    FileAttributesResponse,
    FileDetailResponse,
    FileSchema,
    FileStatusListRequest,
    FileStatusListResponse,
    FileStatusResponse,
    FileVersionSchema,
    IngestJobSchema,
    JobStatusListRequest,
    JobStatusListResponse,
    JobStatusResponse,
    ReingestResponse,
    UploadResponse,
)
from ..storage.conflicts import resolve_name_conflict
from ..storage.filesystem import FileStorageManager, StorageConfig

router = APIRouter()
_INGEST_ENGINES = {"ragflow", "ultrarag"}


def _get_context(
    tenant_id: Optional[str],
    space_id: Optional[str],
    user_id: Optional[str],
) -> tuple[str, str, Optional[str]]:
    if not tenant_id or not space_id:
        raise HTTPException(status_code=400, detail="tenant_id and space_id are required headers")
    return tenant_id, space_id, user_id


def _resolve_ingest_engine(value: Optional[str]) -> str:
    raw = (value or os.getenv("KB_DEFAULT_INGEST_ENGINE", "ragflow")).strip().lower()
    if raw not in _INGEST_ENGINES:
        raise HTTPException(status_code=400, detail="invalid ingest_engine")
    return raw


def _parse_attributes(raw: Optional[str]) -> Dict[str, str]:
    if not raw:
        return {}
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="invalid attributes json") from exc
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="attributes must be a JSON object")
    attributes: Dict[str, str] = {}
    for key, value in payload.items():
        if value is None:
            continue
        attributes[str(key)] = str(value)
    return attributes


def _guess_doc_type(file_name: str, ext: str) -> str:
    lower_name = (file_name or "").lower()
    lower_ext = (ext or "").lower()
    if lower_ext in {"txt", "md"}:
        return "clean_text"
    if lower_ext in {"json", "jsonl"}:
        return "structured"
    if "白皮书" in lower_name:
        return "whitepaper"
    if "制度" in lower_name:
        return "institution"
    if "意见" in lower_name or "办法" in lower_name:
        return "policy"
    if lower_ext == "pdf":
        return "pdf"
    return "document"


def _normalize_upload_attributes(
    *,
    file_name: str,
    ext: str,
    dataset_id: str,
    attributes: Dict[str, str],
    lifecycle_status: str,
    replaces_file_version_id: Optional[str],
) -> Dict[str, str]:
    merged = dict(attributes)
    merged.setdefault("dataset_id", dataset_id)
    merged.setdefault("original_name", file_name)
    merged.setdefault("content_format", ext.lower())
    merged.setdefault("doc_type", _guess_doc_type(file_name, ext))
    merged.setdefault("governance_version", "v1")
    merged.setdefault("language", merged.get("language", "zh-CN"))
    merged.setdefault("lifecycle_status", lifecycle_status)
    if replaces_file_version_id:
        merged.setdefault("replaces_file_version_id", replaces_file_version_id)
    if ext.lower() == "pdf":
        merged.setdefault("ingest_review_hint", "prefer_clean_text_if_layout_complex")
    return merged


# 上传文件：支持 folder_id / tag_ids / attributes / conflict
# 流程：计算 sha256 → 本地存储（写入文件系统） → 入库队列写入
@router.post("/files:upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    folder_id: Optional[str] = Form(None),
    tag_ids: Optional[str] = Form(None),
    attributes: Optional[str] = Form(None),
    conflict: str = Form("skip"),
    dataset_id: Optional[str] = Form(None),
    ingest_engine: Optional[str] = Form(None),
    lifecycle_status: str = Form("active"),
    replaces_file_version_id: Optional[str] = Form(None),
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
    user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    tenant_id, space_id, user_id = _get_context(tenant_id, space_id, user_id)
    if not file.filename:
        raise HTTPException(status_code=400, detail="file name is required")

    repo = get_repository()
    storage = FileStorageManager(StorageConfig(root_path=os.getenv("KB_STORAGE_ROOT", "/data/kb")))

    engine = _resolve_ingest_engine(ingest_engine)
    resolved_dataset_id = (dataset_id or os.getenv("KB_DEFAULT_DATASET_ID", "")).strip()
    if not resolved_dataset_id:
        raise HTTPException(status_code=400, detail="dataset_id is required")

    safe_name = file.filename
    if conflict == "rename":
        existing_names = repo.list_names_in_folder(tenant_id, space_id, folder_id)
        safe_name = resolve_name_conflict(file.filename, existing_names)

    file_id = uuid.uuid4().hex
    target_path = storage.build_file_path(
        tenant_id=tenant_id,
        space_id=space_id,
        file_id=file_id,
        original_name=safe_name,
    )
    saved_path, sha256_hex, size_bytes = storage.save_stream_with_hash(
        target_path=target_path,
        stream=file.file,
    )

    # Quota check before proceeding
    qm = get_quota_manager()
    allowed, reason = qm.check_upload_allowed(tenant_id, size_bytes)
    if not allowed:
        try:
            os.remove(saved_path)
        except Exception:
            pass
        raise HTTPException(status_code=429, detail=f"quota exceeded: {reason}")

    duplicate = repo.find_file_by_sha(tenant_id, space_id, sha256_hex)
    if duplicate and conflict == "skip":
        try:
            os.remove(saved_path)
        except Exception:
            pass
        # NOTE: response_model=UploadResponse requires a full payload; otherwise FastAPI will raise 500
        versions = repo.list_file_versions(duplicate.file_id)
        latest = max(versions, key=lambda v: v.version) if versions else None
        return UploadResponse(
            status="duplicate",
            file_id=duplicate.file_id,
            file_version_id=(latest.file_version_id if latest else ""),
            job_id="",
            dataset_id=(latest.dataset_id if latest else resolved_dataset_id),
            sha256=duplicate.sha256,
            size_bytes=duplicate.size_bytes,
            storage_path=duplicate.storage_path,
        )

    if duplicate and conflict == "overwrite":
        file_id = duplicate.file_id
        new_path = storage.build_file_path(
            tenant_id=tenant_id,
            space_id=space_id,
            file_id=file_id,
            original_name=safe_name,
        )
        Path(new_path).parent.mkdir(parents=True, exist_ok=True)
        os.replace(saved_path, new_path)
        saved_path = new_path

    ext = Path(safe_name).suffix.lstrip(".")
    tags: List[str] = [t for t in (tag_ids or "").split(",") if t.strip()]
    attrs = _normalize_upload_attributes(
        file_name=safe_name,
        ext=ext,
        dataset_id=resolved_dataset_id,
        attributes=_parse_attributes(attributes),
        lifecycle_status=(lifecycle_status or "active").strip() or "active",
        replaces_file_version_id=(replaces_file_version_id or "").strip() or None,
    )

    record = repo.create_file_record(
        tenant_id=tenant_id,
        space_id=space_id,
        file_id=file_id,
        folder_id=folder_id,
        original_name=safe_name,
        ext=ext,
        size_bytes=size_bytes,
        sha256=sha256_hex,
        storage_path=saved_path,
        created_by=user_id,
        tag_ids=tags,
        attributes=attrs,
    )

    version = repo.create_file_version(
        tenant_id=tenant_id,
        space_id=space_id,
        file_id=record.file_id,
        dataset_id=resolved_dataset_id,
        sha256=sha256_hex,
        storage_path=saved_path,
        ingest_engine=engine,
        status="STORED",
        lifecycle_status=(lifecycle_status or "active").strip() or "active",
        replaces_file_version_id=(replaces_file_version_id or "").strip() or None,
    )

    job = repo.enqueue_ingest_job(
        tenant_id=tenant_id,
        space_id=space_id,
        file_version_id=version.file_version_id,
        job_type="INGEST",
        dataset_id=resolved_dataset_id,
        ingest_engine=engine,
    )

    repo.update_file_version_status(version.file_version_id, "ENQUEUED")

    qm.record_upload(tenant_id, size_bytes)

    audit_event(
        "file.upload",
        resource_type="file",
        resource_id=record.file_id,
        detail={
            "file_version_id": version.file_version_id,
            "original_name": file.filename,
            "dataset_id": resolved_dataset_id,
            "size_bytes": size_bytes,
            "ingest_engine": engine,
        },
    )

    return UploadResponse(
        status="enqueued",
        file_id=record.file_id,
        file_version_id=version.file_version_id,
        job_id=job.job_id,
        dataset_id=resolved_dataset_id,
        sha256=sha256_hex,
        size_bytes=size_bytes,
        storage_path=saved_path,
        lifecycle_status=(lifecycle_status or "active").strip() or "active",
        replaces_file_version_id=(replaces_file_version_id or "").strip() or None,
    )


# 返回文件与版本信息
@router.get("/files/{file_id}", response_model=FileDetailResponse)
def get_file_detail(
    file_id: str,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    record = repo.get_file(file_id)
    if not record or record.tenant_id != tenant_id or record.space_id != space_id:
        raise HTTPException(status_code=404, detail="file not found")
    versions = repo.list_file_versions(file_id)
    return FileDetailResponse(
        file=FileSchema.model_validate(record),
        versions=[FileVersionSchema.model_validate(v) for v in versions],
    )


@router.get("/ingest_jobs/{job_id}:status", response_model=JobStatusResponse)
def get_job_status(
    job_id: str,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    job = repo.get_job(job_id)
    if not job or job.tenant_id != tenant_id or job.space_id != space_id:
        raise HTTPException(status_code=404, detail="job not found")
    version = repo.get_file_version(job.file_version_id)
    if not version:
        raise HTTPException(status_code=404, detail="file version not found")
    record = repo.get_file(version.file_id)
    if not record:
        raise HTTPException(status_code=404, detail="file not found")
    return JobStatusResponse(
        job=IngestJobSchema.model_validate(job),
        file=FileSchema.model_validate(record),
        file_version=FileVersionSchema.model_validate(version),
    )


@router.post("/ingest_jobs:status", response_model=JobStatusListResponse)
def list_job_statuses(
    req: JobStatusListRequest,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    items: List[JobStatusResponse] = []
    missing: List[str] = []
    for job_id in req.job_ids:
        job = repo.get_job(job_id)
        if not job or job.tenant_id != tenant_id or job.space_id != space_id:
            missing.append(job_id)
            continue
        version = repo.get_file_version(job.file_version_id)
        if not version:
            missing.append(job_id)
            continue
        record = repo.get_file(version.file_id)
        if not record:
            missing.append(job_id)
            continue
        items.append(
            JobStatusResponse(
                job=IngestJobSchema.model_validate(job),
                file=FileSchema.model_validate(record),
                file_version=FileVersionSchema.model_validate(version),
            )
        )
    return JobStatusListResponse(items=items, missing_job_ids=missing)


@router.get("/files/{file_id}:status", response_model=FileStatusResponse)
def get_file_status(
    file_id: str,
    file_version_id: Optional[str] = None,
    version: Optional[int] = None,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    record = repo.get_file(file_id)
    if not record or record.tenant_id != tenant_id or record.space_id != space_id:
        raise HTTPException(status_code=404, detail="file not found")
    versions = repo.list_file_versions(file_id)
    if not versions:
        raise HTTPException(status_code=404, detail="file versions not found")

    target = None
    if file_version_id:
        target = repo.get_file_version(file_version_id)
        if not target or target.file_id != file_id:
            raise HTTPException(status_code=404, detail="file version not found")
    elif version is not None:
        target = next((v for v in versions if v.version == version), None)
        if not target:
            raise HTTPException(status_code=404, detail="file version not found")
    else:
        target = sorted(versions, key=lambda x: x.version)[-1]

    job = repo.get_latest_job_for_version(target.file_version_id)
    job_schema = IngestJobSchema.model_validate(job) if job else None
    return FileStatusResponse(
        file_id=record.file_id,
        file_version_id=target.file_version_id,
        version=target.version,
        status=target.status,
        lifecycle_status=target.lifecycle_status,
        ingest_engine=target.ingest_engine,
        dataset_id=target.dataset_id,
        original_name=record.original_name,
        attributes=record.attributes,
        updated_at=target.updated_at,
        job=job_schema,
    )


@router.post("/files:status", response_model=FileStatusListResponse)
def list_file_statuses(
    req: FileStatusListRequest,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    items: List[FileStatusResponse] = []
    missing: List[str] = []
    for file_id in req.file_ids:
        record = repo.get_file(file_id)
        if not record or record.tenant_id != tenant_id or record.space_id != space_id:
            missing.append(file_id)
            continue
        versions = repo.list_file_versions(file_id)
        if not versions:
            missing.append(file_id)
            continue
        target = sorted(versions, key=lambda x: x.version)[-1]
        job = repo.get_latest_job_for_version(target.file_version_id) if req.include_job else None
        job_schema = IngestJobSchema.model_validate(job) if job else None
        items.append(
            FileStatusResponse(
                file_id=record.file_id,
                file_version_id=target.file_version_id,
                version=target.version,
                status=target.status,
                lifecycle_status=target.lifecycle_status,
                ingest_engine=target.ingest_engine,
                dataset_id=target.dataset_id,
                original_name=record.original_name,
                attributes=record.attributes,
                updated_at=target.updated_at,
                job=job_schema,
            )
        )
    return FileStatusListResponse(items=items, missing_file_ids=missing)


@router.post("/files/{file_id}:set_attributes", response_model=FileAttributesResponse)
def set_file_attributes(
    file_id: str,
    req: FileAttributesRequest,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    record = repo.get_file(file_id)
    if not record or record.tenant_id != tenant_id or record.space_id != space_id:
        raise HTTPException(status_code=404, detail="file not found")
    updated = repo.update_file_attributes(file_id, attributes=req.attributes, mode=req.mode)
    if not updated:
        raise HTTPException(status_code=404, detail="file not found")
    return FileAttributesResponse(file_id=file_id, attributes=updated.attributes, mode=req.mode)


@router.post("/files/{file_id}:reingest", response_model=ReingestResponse)
def reingest_file(
    file_id: str,
    engine: Optional[str] = None,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    repo = get_repository()
    record = repo.get_file(file_id)
    if not record or record.tenant_id != tenant_id or record.space_id != space_id:
        raise HTTPException(status_code=404, detail="file not found")
    versions = repo.list_file_versions(file_id)
    if not versions:
        raise HTTPException(status_code=404, detail="file versions not found")
    latest = sorted(versions, key=lambda x: x.version)[-1]

    engine_to_use = _resolve_ingest_engine(engine or latest.ingest_engine)
    job = repo.enqueue_ingest_job(
        tenant_id=tenant_id,
        space_id=space_id,
        file_version_id=latest.file_version_id,
        job_type="REINGEST",
        dataset_id=latest.dataset_id,
        ingest_engine=engine_to_use,
    )
    return ReingestResponse(
        status="reingest_enqueued",
        job_id=job.job_id,
        file_version_id=latest.file_version_id,
    )


LOGGER = __import__("logging").getLogger("kb.api.files")


@router.delete("/files/{file_id}", response_model=DeleteResponse)
def delete_file(
    file_id: str,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
    user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    """Soft-delete a file and clean up Ragflow documents.

    Flow:
    1. Validate tenant ownership
    2. Collect all Ragflow document_ids associated with this file
    3. Delete documents from Ragflow (best-effort)
    4. Mark all file versions as DELETED
    5. Soft-delete the file record
    6. Invalidate search cache for affected datasets
    """
    tenant_id, space_id, user_id = _get_context(tenant_id, space_id, user_id)
    repo = get_repository()

    record = repo.get_file(file_id)
    if not record or record.tenant_id != tenant_id or record.space_id != space_id:
        raise HTTPException(status_code=404, detail="file not found")
    if record.is_deleted:
        raise HTTPException(status_code=410, detail="file already deleted")

    # Collect document references before deleting
    ragflow_cleanup = "skipped"
    deleted_docs = 0
    if hasattr(repo, "list_document_ids_for_file"):
        doc_refs = repo.list_document_ids_for_file(file_id)
    else:
        doc_refs = []

    # Best-effort Ragflow cleanup
    if doc_refs:
        try:
            from ..adapters.ragflow import RagflowClient, load_config as rf_load_config, load_dataset_map
            rf_config = rf_load_config()
            client = RagflowClient(rf_config)
            mapping = load_dataset_map(rf_config.dataset_map_path)

            by_dataset: Dict[str, List[str]] = {}
            for dataset_id, doc_id, engine in doc_refs:
                if engine == "ragflow":
                    cfg = mapping.get(dataset_id)
                    ragflow_ds_id = cfg["ragflow_dataset_id"] if cfg else dataset_id
                    by_dataset.setdefault(ragflow_ds_id, []).append(doc_id)

            for ragflow_ds_id, doc_ids in by_dataset.items():
                try:
                    _delete_ragflow_documents(client, ragflow_ds_id, doc_ids)
                    deleted_docs += len(doc_ids)
                except Exception as exc:
                    LOGGER.warning("ragflow delete failed for dataset=%s: %s", ragflow_ds_id, exc)

            ragflow_cleanup = "ok" if deleted_docs > 0 else "partial"
        except Exception as exc:
            LOGGER.warning("ragflow cleanup skipped: %s", exc)
            ragflow_cleanup = "error"

    # Clean up document index
    if hasattr(repo, "delete_document_index_for_file"):
        repo.delete_document_index_for_file(file_id)

    # Mark versions as deleted
    deleted_versions = 0
    if hasattr(repo, "mark_versions_deleted"):
        deleted_versions = repo.mark_versions_deleted(file_id)
    else:
        versions = repo.list_file_versions(file_id)
        for v in versions:
            repo.update_file_version_status(v.file_version_id, "DELETED")
            deleted_versions += 1

    # Soft-delete the file record
    if hasattr(repo, "soft_delete_file"):
        repo.soft_delete_file(file_id)

    # Update quota usage
    get_quota_manager().record_delete(tenant_id, record.size_bytes)

    # Invalidate search cache
    try:
        from ..core.cache import invalidate_cache_for_dataset
        versions = repo.list_file_versions(file_id)
        dataset_ids = {v.dataset_id for v in versions if v.dataset_id}
        for ds_id in dataset_ids:
            invalidate_cache_for_dataset(tenant_id, ds_id)
    except Exception:
        pass

    LOGGER.info(
        "file deleted: file_id=%s tenant=%s user=%s versions=%d docs=%d ragflow=%s",
        file_id, tenant_id, user_id or "-", deleted_versions, deleted_docs, ragflow_cleanup,
    )

    audit_event(
        "file.delete",
        resource_type="file",
        resource_id=file_id,
        detail={
            "deleted_versions": deleted_versions,
            "deleted_documents": deleted_docs,
            "ragflow_cleanup": ragflow_cleanup,
        },
    )

    return DeleteResponse(
        status="deleted",
        file_id=file_id,
        deleted_versions=deleted_versions,
        deleted_documents=deleted_docs,
        ragflow_cleanup=ragflow_cleanup,
    )


# ---- Batch operations ----

@router.post("/files:batch_delete", response_model=BatchDeleteResponse)
def batch_delete_files(
    req: BatchDeleteRequest,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
    user_id: Optional[str] = Header(None, alias="X-User-Id"),
):
    """Delete multiple files in a single request."""
    tenant_id, space_id, user_id = _get_context(tenant_id, space_id, user_id)
    results: List[BatchDeleteItemResult] = []
    succeeded = 0
    failed = 0

    for file_id in req.file_ids:
        try:
            repo = get_repository()
            record = repo.get_file(file_id)
            if not record or record.tenant_id != tenant_id or record.space_id != space_id:
                results.append(BatchDeleteItemResult(file_id=file_id, status="not_found", error="file not found"))
                failed += 1
                continue
            if record.is_deleted:
                results.append(BatchDeleteItemResult(file_id=file_id, status="already_deleted"))
                succeeded += 1
                continue

            deleted_versions = 0
            if hasattr(repo, "delete_document_index_for_file"):
                repo.delete_document_index_for_file(file_id)
            if hasattr(repo, "mark_versions_deleted"):
                deleted_versions = repo.mark_versions_deleted(file_id)
            if hasattr(repo, "soft_delete_file"):
                repo.soft_delete_file(file_id)

            audit_event(
                "file.batch_delete",
                resource_type="file",
                resource_id=file_id,
                detail={"deleted_versions": deleted_versions},
            )
            results.append(BatchDeleteItemResult(
                file_id=file_id, status="deleted", deleted_versions=deleted_versions,
            ))
            succeeded += 1
        except Exception as exc:
            results.append(BatchDeleteItemResult(file_id=file_id, status="error", error=str(exc)))
            failed += 1

    return BatchDeleteResponse(total=len(req.file_ids), succeeded=succeeded, failed=failed, results=results)


@router.post("/files:batch_reingest", response_model=BatchReingestResponse)
def batch_reingest_files(
    req: BatchReingestRequest,
    tenant_id: Optional[str] = Header(None, alias="X-Tenant-Id"),
    space_id: Optional[str] = Header(None, alias="X-Space-Id"),
):
    """Re-ingest multiple files in a single request."""
    tenant_id, space_id, _ = _get_context(tenant_id, space_id, None)
    results: List[BatchReingestItemResult] = []
    succeeded = 0
    failed = 0

    for file_id in req.file_ids:
        try:
            repo = get_repository()
            record = repo.get_file(file_id)
            if not record or record.tenant_id != tenant_id or record.space_id != space_id:
                results.append(BatchReingestItemResult(file_id=file_id, status="not_found", error="file not found"))
                failed += 1
                continue
            if record.is_deleted:
                results.append(BatchReingestItemResult(file_id=file_id, status="skipped", error="file is deleted"))
                failed += 1
                continue

            versions = repo.list_file_versions(file_id)
            if not versions:
                results.append(BatchReingestItemResult(file_id=file_id, status="error", error="no versions"))
                failed += 1
                continue

            latest = sorted(versions, key=lambda x: x.version)[-1]
            engine_to_use = _resolve_ingest_engine(req.ingest_engine or latest.ingest_engine)

            job = repo.enqueue_ingest_job(
                tenant_id=tenant_id,
                space_id=space_id,
                file_version_id=latest.file_version_id,
                job_type="REINGEST",
                dataset_id=latest.dataset_id,
                ingest_engine=engine_to_use,
            )

            audit_event(
                "file.batch_reingest",
                resource_type="file",
                resource_id=file_id,
                detail={"job_id": job.job_id, "engine": engine_to_use},
            )
            results.append(BatchReingestItemResult(
                file_id=file_id, status="reingest_enqueued", job_id=job.job_id,
            ))
            succeeded += 1
        except Exception as exc:
            results.append(BatchReingestItemResult(file_id=file_id, status="error", error=str(exc)))
            failed += 1

    return BatchReingestResponse(total=len(req.file_ids), succeeded=succeeded, failed=failed, results=results)


def _delete_ragflow_documents(client, dataset_id: str, doc_ids: List[str]) -> None:
    """Delete documents from Ragflow via API."""
    import requests as _requests
    url = f"{client._config.base_url}/api/v1/datasets/{dataset_id}/documents"
    for doc_id in doc_ids:
        try:
            resp = _requests.delete(
                f"{url}/{doc_id}",
                headers=client._headers(),
                timeout=client._config.timeout_sec,
                verify=client._config.verify_tls,
            )
            if resp.status_code < 400:
                continue
            # Fallback: try batch delete
            resp2 = _requests.delete(
                url,
                json={"ids": [doc_id]},
                headers=client._headers(),
                timeout=client._config.timeout_sec,
                verify=client._config.verify_tls,
            )
            resp2.raise_for_status()
        except Exception as exc:
            LOGGER.warning("ragflow doc delete failed: dataset=%s doc=%s err=%s", dataset_id, doc_id, exc)
