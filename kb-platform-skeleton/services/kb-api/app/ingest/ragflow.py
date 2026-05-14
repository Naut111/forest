from __future__ import annotations

"""Ragflow 入库适配（上传 + 解析/切块）。

职责：
- 将本地文件上传到 Ragflow，并触发解析/切块
- 轮询文档状态，未完成时可抛出可重试异常

生产化要点：
- 需要控制轮询频率、超时与重试策略

TODO：
- 增加文档状态的更精细判定与结构化日志
- 删除合规：Ragflow 侧文档清理与回写状态
"""

import time
import logging
import os
from typing import Dict, List, Optional

from ..adapters.ragflow import RagflowClient, load_config as load_ragflow_config, load_dataset_map as load_ragflow_map
from ..core.utils import coerce_str
from .errors import FatalIngestError, RetryableIngestError

LOGGER = logging.getLogger("kb.ingest.ragflow")

_READY_RUN_VALUES = {"ready", "done", "success", "finished", "completed"}


def _extract_document_ids(items: List[Dict[str, object]]) -> List[str]:
    # 从上传结果中提取 document_id 列表
    ids: List[str] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        doc_id = coerce_str(item.get("document_id") or item.get("doc_id") or item.get("id"))
        if doc_id:
            ids.append(doc_id)
    return ids


def ingest_file(
    *,
    dataset_id: str,
    file_path: str,
    file_name: str,
    attributes: Optional[Dict[str, str]] = None,
) -> List[str]:
    # 完成上传与切块触发，并在需要时轮询状态
    config = load_ragflow_config()
    mapping = load_ragflow_map(config.dataset_map_path)
    mapped = mapping.get(dataset_id)
    if not mapped:
        raise FatalIngestError(f"ragflow dataset_id not mapped: {dataset_id}")
    ragflow_dataset_id = mapped["ragflow_dataset_id"]
    client = RagflowClient(config)

    # 前置校验：embedding model 未配置会导致切块任务必失败（Ragflow 日志常见：Model(@None) not authorized）
    try:
        ds = client.get_dataset(dataset_id=ragflow_dataset_id)
    except Exception as exc:  # noqa: BLE001
        raise RetryableIngestError(f"ragflow get_dataset failed: {exc}") from exc
    embedding_model = coerce_str(ds.get("embedding_model")) or ""
    if not embedding_model.strip():
        # 说明：
        # - Ragflow UI/内部切块实际使用的 embedding 可能不一定会反映到 /api/v1/datasets 列表接口的 embedding_model 字段上
        # - 因此这里默认不阻断入库，仅做告警；需要严格校验时再通过环境变量开启
        require = (os.getenv("KB_RAGFLOW_REQUIRE_DATASET_EMBEDDING_MODEL", "false") or "false").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        msg = (
            "ragflow dataset embedding_model is empty; configure an embedding model in Ragflow UI "
            f"and bind it to dataset_id={ragflow_dataset_id}"
        )
        if require:
            raise FatalIngestError(msg)
        LOGGER.warning("%s (bypassed by KB_RAGFLOW_REQUIRE_DATASET_EMBEDDING_MODEL=false)", msg)

    items = client.upload_document(
        dataset_id=ragflow_dataset_id,
        file_path=file_path,
        file_name=file_name,
        metadata=attributes,
    )
    document_ids = _extract_document_ids(items)
    if not document_ids:
        raise RetryableIngestError("ragflow upload returned empty document_ids")
    client.trigger_chunks(dataset_id=ragflow_dataset_id, document_ids=document_ids)
    if config.ingest_poll_max_attempts <= 0:
        return document_ids
    last_poll_error: Optional[str] = None
    for _ in range(config.ingest_poll_max_attempts):
        time.sleep(max(0.1, config.ingest_poll_interval_sec))
        try:
            docs = client.list_documents(dataset_id=ragflow_dataset_id, document_ids=document_ids)
            last_poll_error = None
        except Exception as exc:  # noqa: BLE001
            # Ragflow 在切块期间偶发 503/超时是常见的，这里不立即失败，
            # 继续轮询直到超时上限；最后再统一抛出可重试错误。
            last_poll_error = str(exc)
            continue
        if not docs:
            continue
        ready = True
        for doc in docs:
            run_state = coerce_str(doc.get("run") or doc.get("status") or doc.get("state")) or ""
            if run_state and run_state.strip().lower() not in _READY_RUN_VALUES:
                ready = False
                break
        if ready:
            return document_ids
    if last_poll_error:
        raise RetryableIngestError(f"ragflow documents not ready: last_poll_error={last_poll_error}")
    raise RetryableIngestError("ragflow documents not ready")
