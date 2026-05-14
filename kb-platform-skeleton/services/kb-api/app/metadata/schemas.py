from __future__ import annotations

"""元数据 API schema（用于接口与序列化）。"""

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class FileSchema(BaseModel):
    """文件元数据结构（与 FileRecord 对齐）。"""

    model_config = ConfigDict(from_attributes=True)

    file_id: str
    tenant_id: str
    space_id: str
    folder_id: Optional[str] = None
    original_name: str
    ext: str
    size_bytes: int
    sha256: str
    storage_path: str
    is_deleted: bool
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    tag_ids: List[str] = Field(default_factory=list)
    attributes: Dict[str, str] = Field(default_factory=dict)


class FileVersionSchema(BaseModel):
    """文件版本结构（与 FileVersionRecord 对齐）。"""

    model_config = ConfigDict(from_attributes=True)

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
    error: Optional[str] = None
    lifecycle_status: str = "active"
    replaces_file_version_id: Optional[str] = None
    superseded_by_file_version_id: Optional[str] = None
    canonical_doc_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class UploadResponse(BaseModel):
    status: str
    file_id: str
    file_version_id: str
    job_id: str
    dataset_id: str
    sha256: str
    size_bytes: int
    storage_path: str
    lifecycle_status: str = "active"
    replaces_file_version_id: Optional[str] = None


class FileDetailResponse(BaseModel):
    file: FileSchema
    versions: List[FileVersionSchema] = Field(default_factory=list)


class FileAttributesRequest(BaseModel):
    attributes: Dict[str, str] = Field(default_factory=dict)
    mode: Literal["merge", "replace"] = "replace"


class FileAttributesResponse(BaseModel):
    file_id: str
    attributes: Dict[str, str] = Field(default_factory=dict)
    mode: Literal["merge", "replace"] = "replace"


class IngestJobSchema(BaseModel):
    """入库任务结构（用于状态展示）。"""

    model_config = ConfigDict(from_attributes=True)

    job_id: str
    status: str
    job_type: str
    dataset_id: str
    ingest_engine: str
    attempts: int
    next_run_at: datetime
    last_error: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class FileStatusResponse(BaseModel):
    """文件状态响应（以最新版本为主）。"""

    file_id: str
    file_version_id: str
    version: int
    status: str
    lifecycle_status: str = "active"
    ingest_engine: str
    dataset_id: str
    original_name: str
    attributes: Dict[str, str] = Field(default_factory=dict)
    updated_at: datetime
    job: Optional[IngestJobSchema] = None


class JobStatusResponse(BaseModel):
    """任务状态响应（含文件与版本信息）。"""

    job: IngestJobSchema
    file: FileSchema
    file_version: FileVersionSchema


class FileStatusListRequest(BaseModel):
    file_ids: List[str] = Field(..., min_length=1)
    include_job: bool = True


class FileStatusListResponse(BaseModel):
    items: List[FileStatusResponse] = Field(default_factory=list)
    missing_file_ids: List[str] = Field(default_factory=list)


class JobStatusListRequest(BaseModel):
    job_ids: List[str] = Field(..., min_length=1)


class JobStatusListResponse(BaseModel):
    items: List[JobStatusResponse] = Field(default_factory=list)
    missing_job_ids: List[str] = Field(default_factory=list)


class ReingestResponse(BaseModel):
    status: str
    job_id: str
    file_version_id: str


class DeleteResponse(BaseModel):
    status: str
    file_id: str
    deleted_versions: int = 0
    deleted_documents: int = 0
    ragflow_cleanup: str = "skipped"


# ---- Batch operation schemas ----

class BatchDeleteRequest(BaseModel):
    file_ids: List[str] = Field(..., min_length=1, max_length=100)


class BatchDeleteItemResult(BaseModel):
    file_id: str
    status: str
    deleted_versions: int = 0
    deleted_documents: int = 0
    error: Optional[str] = None


class BatchDeleteResponse(BaseModel):
    total: int
    succeeded: int
    failed: int
    results: List[BatchDeleteItemResult] = Field(default_factory=list)


class BatchReingestRequest(BaseModel):
    file_ids: List[str] = Field(..., min_length=1, max_length=100)
    ingest_engine: Optional[str] = None


class BatchReingestItemResult(BaseModel):
    file_id: str
    status: str
    job_id: Optional[str] = None
    error: Optional[str] = None


class BatchReingestResponse(BaseModel):
    total: int
    succeeded: int
    failed: int
    results: List[BatchReingestItemResult] = Field(default_factory=list)
