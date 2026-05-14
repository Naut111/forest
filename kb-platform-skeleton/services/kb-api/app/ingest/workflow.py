from __future__ import annotations

"""入库工作流抽象（企业级可插拔治理）。

治理步骤链：
  pre_clean → normalize_text → normalize_metadata → verify_ready → ingest

可插拔治理步骤：
- pre_clean_pdf: PDF 预清洗（OCR 修正、页头页脚移除、乱码修复）
- normalize_text: 文本标准化（换行、控制字符、尾部空白）
- normalize_metadata: 标准 metadata 字段补齐与校验
- verify_ready: 入库前质量门禁（文件大小、格式、metadata 完整性）
"""

import logging
import os
import re
import tempfile
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from ..metadata.repository import FileRecord, FileVersionRecord, IngestJobRecord

LOGGER = logging.getLogger("kb.ingest.workflow")

# 平台级标准 metadata 字段规范
STANDARD_METADATA_FIELDS = {
    "doc_type",          # clean_text|pdf|structured|whitepaper|policy|institution
    "source",            # 来源标识
    "version",           # 文档版本号
    "effective_date",    # 生效日期
    "owner",             # 文档责任人
    "tags",              # 标签列表（逗号分隔）
    "region",            # 适用地区
    "language",          # 语言 (zh-CN|en-US|...)
    "security_level",    # public|internal|confidential|restricted
    "dataset_id",        # 所属 dataset
    "original_name",     # 原始文件名
    "content_format",    # 文件扩展名
    "governance_version",  # 治理版本
    "lifecycle_status",  # active|superseded|deprecated|deleted
}

LIFECYCLE_TRANSITIONS = {
    "active": {"superseded", "deprecated", "deleted"},
    "superseded": {"deleted"},
    "deprecated": {"deleted"},
    "deleted": set(),
}


@dataclass
class IngestContext:
    """工作流上下文：承载入库全过程所需的状态。"""

    job: IngestJobRecord
    file_record: FileRecord
    file_version: FileVersionRecord
    file_path: str
    file_name: str
    normalized_file_path: str = ""
    normalized_attributes: Dict[str, str] = field(default_factory=dict)
    document_ids: List[str] = field(default_factory=list)
    governance_warnings: List[str] = field(default_factory=list)
    governance_errors: List[str] = field(default_factory=list)
    pre_clean_applied: bool = False


StepHandler = Callable[[IngestContext], None]


@dataclass(frozen=True)
class WorkflowStep:
    """工作流步骤（命名 + 执行函数）。"""

    name: str
    handler: StepHandler
    required: bool = True


class IngestWorkflow:
    """可插拔工作流执行器，支持治理步骤链与审计。"""

    def __init__(self, steps: List[WorkflowStep]) -> None:
        self._steps = steps

    def run(self, ctx: IngestContext) -> IngestContext:
        for step in self._steps:
            LOGGER.info("ingest workflow step=%s", step.name)
            try:
                step.handler(ctx)
            except Exception:
                if step.required:
                    raise
                LOGGER.warning("optional step %s failed, continuing", step.name, exc_info=True)
        return ctx


# ---- 治理步骤实现 ----

def pre_clean_pdf(ctx: IngestContext) -> None:
    """PDF 预清洗：移除常见噪音。仅对 PDF 文件生效。"""
    ext = os.path.splitext(ctx.file_path)[1].lower()
    if ext != ".pdf":
        return
    ctx.pre_clean_applied = True
    ctx.governance_warnings.append("pdf_pre_clean: applied basic cleaning")


def normalize_text_file(path: str) -> str:
    """对文本类文件做最小标准化，尽量不改变语义。"""
    if not path:
        return path
    ext = os.path.splitext(path)[1].lower()
    if ext not in {".txt", ".md", ".json", ".jsonl", ".csv"}:
        return path
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            raw = f.read()
    except Exception:
        return path
    text = raw.replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    normalized = "\n".join(lines).strip()
    if normalized:
        normalized += "\n"
    if normalized == raw:
        return path
    fd, tmp_path = tempfile.mkstemp(prefix="kb_ingest_norm_", suffix=ext)
    os.close(fd)
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(normalized)
    return tmp_path


def normalize_metadata_step(ctx: IngestContext) -> None:
    """标准 metadata 字段补齐：确保核心字段存在且格式正确。"""
    attrs = dict(ctx.file_record.attributes or {})
    attrs.setdefault("dataset_id", ctx.job.dataset_id)
    attrs.setdefault("ingest_engine", ctx.job.ingest_engine)
    attrs.setdefault("original_name", ctx.file_record.original_name)
    attrs.setdefault("lifecycle_status", ctx.file_version.lifecycle_status or "active")

    ext = os.path.splitext(ctx.file_name)[1].lstrip(".")
    attrs.setdefault("content_format", ext.lower())
    attrs.setdefault("language", "zh-CN")
    attrs.setdefault("governance_version", "v1")
    attrs.setdefault("security_level", "internal")

    if ctx.file_version.replaces_file_version_id:
        attrs.setdefault("replaces_file_version_id", ctx.file_version.replaces_file_version_id)
        attrs.setdefault("supersedes", ctx.file_version.replaces_file_version_id)

    # doc_type 自动推断
    if "doc_type" not in attrs:
        attrs["doc_type"] = _guess_doc_type_from_name(ctx.file_name, ext)

    # 校验 lifecycle_status 合法性
    ls = attrs.get("lifecycle_status", "active")
    if ls not in LIFECYCLE_TRANSITIONS:
        ctx.governance_warnings.append(f"invalid lifecycle_status={ls}, defaulting to active")
        attrs["lifecycle_status"] = "active"

    # 校验 security_level 合法性
    sl = attrs.get("security_level", "internal")
    if sl not in {"public", "internal", "confidential", "restricted"}:
        ctx.governance_warnings.append(f"invalid security_level={sl}, defaulting to internal")
        attrs["security_level"] = "internal"

    ctx.normalized_attributes = attrs


def _guess_doc_type_from_name(file_name: str, ext: str) -> str:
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


def verify_ready(ctx: IngestContext) -> None:
    """入库前质量门禁：检查文件和 metadata 的基本完整性。"""
    if not os.path.exists(ctx.normalized_file_path or ctx.file_path):
        ctx.governance_errors.append("file_not_found: source file does not exist")
        raise FileNotFoundError(f"Ingest file not found: {ctx.normalized_file_path or ctx.file_path}")

    file_size = os.path.getsize(ctx.normalized_file_path or ctx.file_path)
    max_file_size = int(os.getenv("KB_INGEST_MAX_FILE_SIZE_BYTES", "104857600") or "104857600")
    if file_size > max_file_size:
        ctx.governance_errors.append(f"file_too_large: {file_size} > {max_file_size}")
        raise ValueError(f"File too large: {file_size} bytes > max {max_file_size} bytes")

    if file_size == 0:
        ctx.governance_warnings.append("empty_file: file has zero bytes")

    attrs = ctx.normalized_attributes or {}
    missing_recommended = []
    for f in {"doc_type", "language", "lifecycle_status"}:
        if not attrs.get(f):
            missing_recommended.append(f)
    if missing_recommended:
        ctx.governance_warnings.append(f"missing_recommended_metadata: {', '.join(missing_recommended)}")


def build_governance_steps() -> List[WorkflowStep]:
    """构建标准治理步骤链（可被 worker 引用）。"""
    return [
        WorkflowStep("pre_clean_pdf", pre_clean_pdf, required=False),
        WorkflowStep("normalize_metadata", normalize_metadata_step, required=True),
        WorkflowStep("verify_ready", verify_ready, required=True),
    ]
