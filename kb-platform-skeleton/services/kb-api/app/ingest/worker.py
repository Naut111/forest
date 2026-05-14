from __future__ import annotations

"""异步入库 Worker。

职责：
- 领取入库任务，调用 Ragflow / UltraRAG 进行解析入库并回写状态

已落地：
- Ragflow / UltraRAG 入库执行
- 重试与死信归档、失败告警

生产化要点：
- 需要可靠的任务锁、幂等处理、重试与死信归档策略

TODO：
- 增加分布式锁/租约、任务可观测性与批量调度优化
- 大批量上传后入库吞吐评估与分批执行策略
- 删除任务类型（DELETE）与合规审计流程
"""

import logging
import os
import random
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import requests

from ..adapters.ultrarag import load_dataset_map as load_ultrarag_map
from ..core.utils import coerce_str, utcnow
from ..metadata.repository import IngestJobRecord, get_repository
from .errors import FatalIngestError, RetryableIngestError
from .ragflow import ingest_file as ingest_ragflow_file
from .ultrarag import ingest_file as ingest_ultrarag_file
from .workflow import (
    IngestContext,
    IngestWorkflow,
    WorkflowStep,
    build_governance_steps,
    normalize_text_file,
)

LOGGER = logging.getLogger("kb.ingest.worker")


class _SkipIngestSignal(Exception):
    """Raised when ingest should be skipped (e.g. content unchanged)."""


@dataclass(frozen=True)
class IngestRetryPolicy:
    max_attempts: int
    base_delay_sec: float
    max_delay_sec: float
    jitter_sec: float


def _load_retry_policy() -> IngestRetryPolicy:
    return IngestRetryPolicy(
        max_attempts=int(os.getenv("KB_INGEST_MAX_ATTEMPTS", "3") or "3"),
        base_delay_sec=float(os.getenv("KB_INGEST_RETRY_BASE_SEC", "5") or "5"),
        max_delay_sec=float(os.getenv("KB_INGEST_RETRY_MAX_SEC", "300") or "300"),
        jitter_sec=float(os.getenv("KB_INGEST_RETRY_JITTER_SEC", "1") or "1"),
    )


def _parse_code_list(value: str) -> List[int]:
    codes: List[int] = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            codes.append(int(part))
        except ValueError:
            continue
    return codes


def _load_retry_code_sets() -> Dict[str, List[int]]:
    retry_codes = _parse_code_list(
        os.getenv("KB_INGEST_RETRY_HTTP_CODES", "408,409,425,429,500,502,503,504") or ""
    )
    fatal_codes = _parse_code_list(os.getenv("KB_INGEST_FATAL_HTTP_CODES", "400,401,403,404,422") or "")
    return {"retry": retry_codes, "fatal": fatal_codes}


def _extract_status_code(exc: Exception) -> Optional[int]:
    if isinstance(exc, requests.HTTPError):
        resp = exc.response
        if resp is not None:
            return resp.status_code
    resp = getattr(exc, "response", None)
    if resp is not None and hasattr(resp, "status_code"):
        try:
            return int(resp.status_code)
        except (TypeError, ValueError):
            return None
    return None


def _is_retryable_error(exc: Exception) -> bool:
    if isinstance(exc, RetryableIngestError):
        return True
    if isinstance(exc, FatalIngestError):
        return False
    code = _extract_status_code(exc)
    if code is None:
        return True
    code_sets = _load_retry_code_sets()
    if code in code_sets["fatal"]:
        return False
    if code in code_sets["retry"]:
        return True
    return code >= 500


def _next_retry_delay(policy: IngestRetryPolicy, next_attempt: int) -> float:
    exponent = max(0, next_attempt - 1)
    delay = min(policy.max_delay_sec, policy.base_delay_sec * (2**exponent))
    if policy.jitter_sec > 0:
        delay += random.uniform(0, policy.jitter_sec)
    return max(0.0, delay)


@dataclass(frozen=True)
class IngestAlertConfig:
    enabled: bool
    webhook_url: str
    slack_webhook_url: str
    email_webhook_url: str
    timeout_sec: float


def _load_alert_config() -> IngestAlertConfig:
    return IngestAlertConfig(
        enabled=(os.getenv("KB_INGEST_ALERT_ENABLED", "true") or "true").lower() in {"1", "true", "yes"},
        webhook_url=(os.getenv("KB_INGEST_ALERT_WEBHOOK_URL", "") or "").strip(),
        slack_webhook_url=(os.getenv("KB_INGEST_ALERT_SLACK_WEBHOOK_URL", "") or "").strip(),
        email_webhook_url=(os.getenv("KB_INGEST_ALERT_EMAIL_WEBHOOK_URL", "") or "").strip(),
        timeout_sec=float(os.getenv("KB_INGEST_ALERT_TIMEOUT_SEC", "5") or "5"),
    )


def _post_json(url: str, payload: Dict[str, object], timeout_sec: float) -> None:
    if not url:
        return
    requests.post(url, json=payload, timeout=timeout_sec)


def _notify_failure(
    *,
    job: IngestJobRecord,
    error: str,
    retrying: bool,
    status_code: Optional[int],
    next_run_at: Optional[datetime],
) -> None:
    config = _load_alert_config()
    if not config.enabled:
        return
    base_payload = {
        "job_id": job.job_id,
        "tenant_id": job.tenant_id,
        "space_id": job.space_id,
        "file_version_id": job.file_version_id,
        "dataset_id": job.dataset_id,
        "ingest_engine": job.ingest_engine,
        "job_type": job.job_type,
        "attempts": job.attempts,
        "retrying": retrying,
        "status_code": status_code,
        "error": error,
        "next_run_at": next_run_at.isoformat() if next_run_at else None,
    }
    try:
        _post_json(config.webhook_url, base_payload, config.timeout_sec)
        _post_json(
            config.slack_webhook_url,
            {"text": f"KB ingest failed: {job.job_id} retrying={retrying} error={error}"},
            config.timeout_sec,
        )
        _post_json(config.email_webhook_url, base_payload, config.timeout_sec)
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning("ingest alert hook failed: %s", exc)


class IngestWorker:
    """
    入库任务执行器：负责领取任务、调用引擎入库并回写状态。

    已落地：
    - Ragflow / UltraRAG 入库执行与错误重试/死信

    TODO：
    - 分布式锁/租约与可观测性增强
    """

    def __init__(self) -> None:
        self._repo = get_repository()

    def _build_workflow(self) -> IngestWorkflow:
        governance = build_governance_steps()
        steps = [
            WorkflowStep("change_detection", self._step_change_detection),
            WorkflowStep("mark_ingesting", self._step_mark_ingesting),
            WorkflowStep("normalize_content", self._step_normalize_content),
            *governance,
            WorkflowStep("normalize_metadata_fallback", self._step_normalize_metadata),
            WorkflowStep("ingest", self._step_ingest),
            WorkflowStep("verify_document_ids", self._step_verify_document_ids),
            WorkflowStep("record_index", self._step_record_index),
            WorkflowStep("mark_ready", self._step_mark_ready),
        ]
        return IngestWorkflow(steps)

    def _step_change_detection(self, ctx: IngestContext) -> None:
        """Skip re-indexing if content hash matches the latest active version."""
        from ..core.versioning import should_skip_reindex
        if should_skip_reindex(self._repo, ctx.file_version.file_id, ctx.file_version.sha256):
            self._repo.update_file_version_status(ctx.file_version.file_version_id, "READY")
            raise _SkipIngestSignal("content unchanged, skipping re-index")

    def _step_mark_ingesting(self, ctx: IngestContext) -> None:
        self._repo.update_file_version_status(ctx.file_version.file_version_id, "INGESTING")

    def _step_normalize_content(self, ctx: IngestContext) -> None:
        ctx.normalized_file_path = normalize_text_file(ctx.file_path)

    def _step_normalize_metadata(self, ctx: IngestContext) -> None:
        # 兜底 metadata 标准化（主逻辑已在 governance 步骤 normalize_metadata_step 中）
        if not ctx.normalized_attributes:
            attrs = dict(ctx.file_record.attributes or {})
            attrs.setdefault("dataset_id", ctx.job.dataset_id)
            attrs.setdefault("ingest_engine", ctx.job.ingest_engine)
            attrs.setdefault("original_name", ctx.file_record.original_name)
            attrs.setdefault("lifecycle_status", ctx.file_version.lifecycle_status or "active")
            if ctx.file_version.replaces_file_version_id:
                attrs.setdefault("replaces_file_version_id", ctx.file_version.replaces_file_version_id)
            ctx.normalized_attributes = attrs

    def _step_ingest(self, ctx: IngestContext) -> None:
        # 调用不同引擎完成入库，并回填 doc_id 列表
        if ctx.job.ingest_engine == "ragflow":
            document_ids = ingest_ragflow_file(
                dataset_id=ctx.job.dataset_id,
                file_path=ctx.normalized_file_path or ctx.file_path,
                file_name=ctx.file_name,
                attributes=ctx.normalized_attributes or ctx.file_record.attributes,
            )
            ctx.document_ids = document_ids
            return
        if ctx.job.ingest_engine == "ultrarag":
            mapping = load_ultrarag_map()
            cfg = mapping.get(ctx.job.dataset_id) or {}
            if not cfg:
                raise FatalIngestError(f"ultrarag dataset_id not mapped: {ctx.job.dataset_id}")
            doc_id = ingest_ultrarag_file(
                file_path=ctx.normalized_file_path or ctx.file_path,
                dataset_id=ctx.job.dataset_id,
                file_version_id=ctx.file_version.file_version_id,
                attributes=ctx.normalized_attributes or ctx.file_record.attributes,
                corpus_path=coerce_str(cfg.get("corpus_path")),
                index_command=coerce_str(cfg.get("index_command")),
                index_workdir=coerce_str(cfg.get("index_workdir")),
            )
            ctx.document_ids = [doc_id] if doc_id else []
            return
        raise FatalIngestError(f"unknown ingest engine: {ctx.job.ingest_engine}")

    def _step_verify_document_ids(self, ctx: IngestContext) -> None:
        if not ctx.document_ids:
            raise RetryableIngestError("ingest succeeded but returned empty document_ids")

    def _step_record_index(self, ctx: IngestContext) -> None:
        # 保存 doc_id -> file_version 的映射，便于检索回查属性
        for doc_id in ctx.document_ids:
            self._repo.record_document_index(
                tenant_id=ctx.job.tenant_id,
                space_id=ctx.job.space_id,
                ingest_engine=ctx.job.ingest_engine,
                dataset_id=ctx.job.dataset_id,
                doc_id=doc_id,
                file_version_id=ctx.file_version.file_version_id,
            )

    def _step_mark_ready(self, ctx: IngestContext) -> None:
        self._repo.update_file_version_status(ctx.file_version.file_version_id, "READY")
        # Invalidate search cache for this dataset so stale results are not served
        try:
            from ..core.cache import invalidate_cache_for_dataset
            invalidate_cache_for_dataset(ctx.job.tenant_id, ctx.job.dataset_id)
        except Exception:  # noqa: BLE001
            pass

    def run_once(self) -> Optional[IngestJobRecord]:
        job = self._repo.claim_next_job()
        if not job:
            return None
        try:
            version = self._repo.get_file_version(job.file_version_id)
            if not version:
                raise FatalIngestError("file_version not found")
            record = self._repo.get_file(version.file_id)
            if not record:
                raise FatalIngestError("file not found")
            file_path = record.storage_path
            # Ragflow 侧展示的文件名应尽量使用用户上传时的 original_name，
            # 而不是存储路径固定的 original.pdf。
            file_name = (record.original_name or "").strip() or Path(file_path).name
            ctx = IngestContext(
                job=job,
                file_record=record,
                file_version=version,
                file_path=file_path,
                file_name=file_name,
            )
            workflow = self._build_workflow()
            workflow.run(ctx)

            self._repo.update_job_status(job.job_id, "DONE")
        except _SkipIngestSignal as skip:
            LOGGER.info("ingest skipped: %s — %s", job.job_id, skip)
            self._repo.update_job_status(job.job_id, "DONE")
            return job
        except Exception as exc:  # noqa: BLE001
            LOGGER.exception("ingest job failed: %s", exc)
            policy = _load_retry_policy()
            next_attempt = (job.attempts if job else 0) + 1
            retryable = _is_retryable_error(exc)
            status_code = _extract_status_code(exc)
            if job and retryable and next_attempt <= policy.max_attempts:
                delay = _next_retry_delay(policy, next_attempt)
                next_run_at = utcnow() + timedelta(seconds=delay)
                self._repo.record_job_retry(
                    job.job_id,
                    error=str(exc),
                    next_run_at=next_run_at,
                )
                self._repo.update_file_version_status(job.file_version_id, "INGESTING", str(exc))
                _notify_failure(
                    job=job,
                    error=str(exc),
                    retrying=True,
                    status_code=status_code,
                    next_run_at=next_run_at,
                )
            else:
                if job:
                    self._repo.record_job_dead(job.job_id, error=str(exc))
                    self._repo.update_file_version_status(job.file_version_id, "FAILED", str(exc))
                    _notify_failure(
                        job=job,
                        error=str(exc),
                        retrying=False,
                        status_code=status_code,
                        next_run_at=None,
                    )
            return job
        finally:
            try:
                if "ctx" in locals() and ctx.normalized_file_path and ctx.normalized_file_path != ctx.file_path:
                    Path(ctx.normalized_file_path).unlink(missing_ok=True)
            except Exception:
                pass


_shutdown_event = threading.Event()


def request_shutdown() -> None:
    """Signal the ingest worker loop to stop gracefully."""
    _shutdown_event.set()
    LOGGER.info("ingest worker shutdown requested")


def run_worker_loop(poll_interval_sec: int = 5) -> None:
    import time

    worker = IngestWorker()
    LOGGER.info("ingest worker loop started (poll_interval_sec=%d)", poll_interval_sec)
    while not _shutdown_event.is_set():
        job = worker.run_once()
        if not job:
            _shutdown_event.wait(timeout=poll_interval_sec)
    LOGGER.info("ingest worker loop stopped gracefully")
