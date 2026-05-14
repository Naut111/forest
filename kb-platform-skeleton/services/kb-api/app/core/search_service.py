from __future__ import annotations

"""检索编排服务层（HTTP/MCP 共用）。

职责：
- 执行 kb.search 的核心逻辑：并行调用多源检索并合并返回
- 集成平台结构化错误、B3 tracing 审计和缓存版本感知
"""

import logging
import os
from typing import Set

from .audit import audit_event
from .cache import cached_search_get, cached_search_set, make_search_cache_key
from .grounding import assess_grounding
from .error_codes import KBACLError, KBBackpressureError, KBValidationError
from .quota import get_quota_manager
from .models import SearchRequest, SearchResponse
from .pipeline_context import clear_pipeline, set_pipeline
from .pipeline_registry import select_pipeline
from .registry import RegistryError, enforce_dataset_acl, get_mcp_dataset_id, validate_dataset_ids
from .request_context import get_request_context
from .search_workflow import SearchContext, build_search_workflow

LOGGER = logging.getLogger("kb.search")


def run_search(req: SearchRequest) -> SearchResponse:
    rctx = get_request_context()

    # 1) 服务端 SSOT 校验：不信任调用方自报 dataset_ids
    try:
        validated = validate_dataset_ids(set(req.dataset_ids))
    except RegistryError as exc:
        raise KBValidationError(str(exc)) from exc

    # 1.1) 多租户强授权（SSOT）：dataset 配置了 grants 时必须匹配 tenant/space
    try:
        enforce_dataset_acl(datasets=validated, tenant_id=rctx.tenant_id, space_id=rctx.space_id)
    except RegistryError as exc:
        raise KBACLError(str(exc)) from exc

    # 1.2) pipeline 选择（SSOT + 灰度路由）
    pipeline = select_pipeline(rctx=rctx, datasets=validated)
    set_pipeline(pipeline)

    # 1.3) 租户查询配额检查
    qm = get_quota_manager()
    query_ok, query_reason = qm.check_query_allowed(rctx.tenant_id)
    if not query_ok:
        raise KBBackpressureError(f"quota exceeded: {query_reason}")

    # 2) source 与 dataset 的强约束：mcp 必须显式授权 OM dataset
    sources: Set[str] = set(req.sources)
    mcp_dataset_id = get_mcp_dataset_id()
    if "mcp" in sources and mcp_dataset_id not in set(req.dataset_ids):
        sources.remove("mcp")

    if not sources:
        raise KBValidationError("sources is required")

    # 3) query-level 缓存（按 tenant/space/data_version 隔离）
    cache_payload = {
        "tenant_id": rctx.tenant_id,
        "space_id": rctx.space_id,
        "data_version": rctx.data_version or "0",
        "pipeline_id": pipeline.id,
        "query": req.query,
        "dataset_ids": sorted(req.dataset_ids),
        "sources": sorted(list(sources)),
        "topk": req.topk,
        "min_score": req.min_score,
        "include_quote": req.include_quote,
        "quote_max_chars": req.quote_max_chars,
        "attribute_filters": req.attribute_filters or {},
    }
    cache_key = make_search_cache_key(cache_payload)
    cached = cached_search_get(cache_key)
    if cached is not None:
        return SearchResponse(**cached)

    # 4) 并发背压：避免高并发把后端打爆（进程内信号量）
    max_conc = int(os.getenv("KB_MAX_CONCURRENT_SEARCHES", "0") or "0")
    if max_conc < 0:
        max_conc = 0

    sem = None
    if max_conc > 0:
        from threading import BoundedSemaphore

        global _kb_search_sem  # type: ignore
        try:
            _kb_search_sem  # type: ignore[name-defined]
        except Exception:
            _kb_search_sem = BoundedSemaphore(value=max_conc)  # type: ignore[name-defined]
        sem = _kb_search_sem  # type: ignore[name-defined]

    if sem is not None:
        acquired = sem.acquire(timeout=0.2)
        if not acquired:
            raise KBBackpressureError("kb.search backpressure: too many concurrent searches")

    try:
        ctx = SearchContext(req=req, sources=sources)
        workflow = build_search_workflow()
        workflow.run(ctx)
        ctx.meta.setdefault("audit", {})
        ctx.meta["audit"].update(
            {
                "request_id": rctx.request_id,
                "actor": rctx.actor,
                "tenant_id": rctx.tenant_id,
                "space_id": rctx.space_id,
                "trace_id": rctx.trace_id,
                "domain": rctx.domain,
                "agent_id": rctx.agent_id,
                "run_id": rctx.run_id,
                "kb_namespace": rctx.kb_namespace,
            }
        )
        LOGGER.info("[%s] kb.search metrics=%s", rctx.log_context(), ctx.meta)
        resp = SearchResponse(items=ctx.truncated_items, error="; ".join(ctx.errors), meta=ctx.meta or None)

        grounding = assess_grounding(req.query, [it.model_dump() for it in resp.items])
        if grounding:
            ctx.meta["grounding"] = {
                "score": grounding.grounding_score,
                "grounded": grounding.grounded_count,
                "weak": grounding.weak_count,
                "unsupported": grounding.unsupported_count,
                "total": grounding.total_citations,
                "citations": [
                    {"index": c.index, "doc_id": c.doc_id, "support_score": c.support_score, "status": c.status}
                    for c in grounding.citations
                ],
            }
            resp.meta = ctx.meta

        cached_search_set(cache_key, resp.model_dump())
        qm.record_query(rctx.tenant_id)

        audit_event(
            "search",
            resource_type="dataset",
            resource_id=",".join(req.dataset_ids[:5]),
            detail={
                "query_len": len(req.query),
                "topk": req.topk,
                "results": len(resp.items),
                "pipeline": pipeline.id,
                "sources": sorted(list(sources)),
            },
        )

        return resp
    finally:
        clear_pipeline()
        if sem is not None:
            try:
                sem.release()
            except Exception:
                pass
