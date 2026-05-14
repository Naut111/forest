from __future__ import annotations

"""检索工作流编排（可插拔步骤）。"""

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set

from ..adapters.om_mcp import search_om_mcp
from ..adapters.ragflow import search_ragflow
from ..adapters.ultrarag import search_ultrarag
from ..metadata.repository import get_repository
from .merge import fuse_inplace, merge_items
from .models import SearchItem, SearchRequest
from .conversation import contextualize_query
from .document_acl import filter_by_document_acl
from .query_rewriter import rewrite_query
from .request_context import get_request_context
from .rerank import rerank_items


@dataclass
class SearchContext:
    """检索工作流上下文：承载请求、结果与统计。"""

    req: SearchRequest
    sources: Set[str]
    start_time: float = field(default_factory=time.perf_counter)
    original_query: str = ""
    items: List[SearchItem] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    meta: Dict[str, object] = field(default_factory=dict)
    filtered_items: List[SearchItem] = field(default_factory=list)
    merged_items: List[SearchItem] = field(default_factory=list)
    truncated_items: List[SearchItem] = field(default_factory=list)


StepHandler = Callable[[SearchContext], None]


@dataclass(frozen=True)
class WorkflowStep:
    """工作流步骤（命名 + 执行函数）。"""

    name: str
    handler: StepHandler


class SearchWorkflow:
    """检索工作流执行器：按步骤组织召回/过滤/合并等流程。"""

    def __init__(self, steps: List[WorkflowStep]) -> None:
        self._steps = steps

    def run(self, ctx: SearchContext) -> SearchContext:
        for step in self._steps:
            step.handler(ctx)
        return ctx


def _score_stats(items: List[SearchItem]) -> Dict[str, float]:
    scores = [item.score for item in items if isinstance(item.score, (int, float))]
    if not scores:
        return {"min": 0.0, "max": 0.0, "avg": 0.0}
    return {
        "min": round(float(min(scores)), 4),
        "max": round(float(max(scores)), 4),
        "avg": round(float(sum(scores)) / len(scores), 4),
    }


def _coerce_attributes(payload: Any) -> Dict[str, str]:
    if not isinstance(payload, dict):
        return {}
    out: Dict[str, str] = {}
    for key, value in payload.items():
        if value is None:
            continue
        out[str(key)] = str(value)
    return out


def _extract_payload_attributes(payload: Optional[Dict[str, Any]]) -> Dict[str, str]:
    if not isinstance(payload, dict):
        return {}
    for key in ("attributes", "metadata", "meta", "attrs"):
        raw = payload.get(key)
        if isinstance(raw, dict):
            return _coerce_attributes(raw)
    return {}


def _ensure_payload_attributes(item: SearchItem, attributes: Dict[str, str]) -> None:
    if not attributes:
        return
    if item.payload is None:
        item.payload = {"attributes": attributes}
        return
    if isinstance(item.payload, dict) and "attributes" not in item.payload:
        item.payload["attributes"] = attributes


def _apply_attribute_filters(items: List[SearchItem], filters: Optional[Dict[str, str]]) -> List[SearchItem]:
    if not filters:
        return items
    repo = get_repository()
    rctx = get_request_context()
    filtered: List[SearchItem] = []
    for item in items:
        attributes = _extract_payload_attributes(item.payload)
        if not attributes and item.source in {"ragflow", "ultrarag"} and item.doc_id:
            # 兜底：向量侧未回传属性时，从本地元数据索引回查
            record = repo.get_file_by_document(
                tenant_id=rctx.tenant_id,
                space_id=rctx.space_id,
                ingest_engine=item.source,
                dataset_id=item.dataset_id,
                doc_id=item.doc_id,
            )
            if record:
                attributes = record.attributes
                _ensure_payload_attributes(item, attributes)
        if not attributes:
            continue
        matched = True
        for key, value in filters.items():
            if attributes.get(key) != value:
                matched = False
                break
        if matched:
            filtered.append(item)
    return filtered


def step_conversation_context(ctx: SearchContext) -> None:
    """Resolve coreferences and enrich query from conversation history."""
    if not ctx.req.conversation_history:
        ctx.meta["conversation"] = {"applied": False, "reason": "no history"}
        return

    result = contextualize_query(ctx.req.query, ctx.req.conversation_history)
    if result.context_used and result.contextualized_query != result.original_query:
        ctx.req = ctx.req.model_copy(update={"query": result.contextualized_query})

    ctx.meta["conversation"] = {
        "applied": result.context_used,
        "strategy": result.strategy,
        "original": result.original_query,
        "contextualized": result.contextualized_query,
        **result.meta,
    }


def step_query_rewrite(ctx: SearchContext) -> None:
    """Query rewriting: expand, decompose, or rewrite the query for better recall."""
    ctx.original_query = ctx.req.query
    result = rewrite_query(ctx.req.query)

    if result.rewritten_query != result.original_query:
        ctx.req = ctx.req.model_copy(update={"query": result.rewritten_query})

    ctx.meta["query_rewrite"] = {
        "original": result.original_query,
        "rewritten": result.rewritten_query,
        "strategies": result.strategy_applied,
        "expansions": result.expansions[:10],
        "sub_queries": result.sub_queries[:5],
        "changed": result.rewritten_query != result.original_query,
    }
    ctx.meta["_sub_queries"] = result.sub_queries


def step_parallel_recall(ctx: SearchContext) -> None:
    """并行召回多源结果并累积 meta。"""

    items: List[SearchItem] = []
    errors: List[str] = []
    meta: Dict[str, object] = {}
    tasks: Dict[Any, str] = {}

    from concurrent.futures import ThreadPoolExecutor, as_completed

    with ThreadPoolExecutor(max_workers=min(3, len(ctx.sources))) as executor:
        if "ragflow" in ctx.sources:
            tasks[executor.submit(search_ragflow, ctx.req)] = "ragflow"
        if "mcp" in ctx.sources:
            tasks[executor.submit(search_om_mcp, ctx.req)] = "mcp"
        if "ultrarag" in ctx.sources:
            tasks[executor.submit(search_ultrarag, ctx.req)] = "ultrarag"

        for future in as_completed(tasks):
            source = tasks[future]
            try:
                if source == "ragflow":
                    rag_items, rag_errors, rag_meta = future.result()
                    items.extend(rag_items)
                    errors.extend(rag_errors)
                    if rag_meta:
                        meta["ragflow"] = rag_meta
                elif source == "mcp":
                    mcp_items, mcp_errors, mcp_meta = future.result()
                    items.extend(mcp_items)
                    errors.extend(mcp_errors)
                    if mcp_meta:
                        meta["mcp"] = mcp_meta
                elif source == "ultrarag":
                    ultra_items, ultra_errors, ultra_meta = future.result()
                    items.extend(ultra_items)
                    errors.extend(ultra_errors)
                    if ultra_meta:
                        meta["ultrarag"] = ultra_meta
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{source} search failed: {exc}")

    ctx.items = items
    ctx.errors = errors
    ctx.meta = meta


def step_sub_query_recall(ctx: SearchContext) -> None:
    """If query was decomposed into sub-queries, recall for each and merge."""
    sub_queries = ctx.meta.get("_sub_queries", [])
    if not sub_queries or not isinstance(sub_queries, list) or len(sub_queries) < 2:
        return

    from concurrent.futures import ThreadPoolExecutor, as_completed

    sub_items: List[SearchItem] = []
    for sq in sub_queries[:3]:
        sub_req = ctx.req.model_copy(update={"query": sq, "topk": max(3, ctx.req.topk // 2)})
        try:
            if "ragflow" in ctx.sources:
                r_items, _, _ = search_ragflow(sub_req)
                sub_items.extend(r_items)
        except Exception as exc:
            ctx.errors.append(f"sub-query recall failed ({sq[:20]}): {exc}")

    if sub_items:
        existing_ids = {(it.doc_id, it.chunk_id) for it in ctx.items}
        new_items = [it for it in sub_items if (it.doc_id, it.chunk_id) not in existing_ids]
        ctx.items.extend(new_items)
        ctx.meta["sub_query_recall"] = {
            "sub_query_count": len(sub_queries),
            "additional_items": len(new_items),
        }


def step_attribute_filter(ctx: SearchContext) -> None:
    """按属性过滤（支持向量侧 metadata 或本地索引兜底）。"""

    ctx.filtered_items = _apply_attribute_filters(ctx.items, ctx.req.attribute_filters)


def step_merge(ctx: SearchContext) -> None:
    """融合 + 去重 + 相邻抑制 + doc collapse。"""

    if not ctx.filtered_items:
        ctx.merged_items = []
        return
    candidates, fusion_meta = fuse_inplace(ctx.filtered_items, topk=max(1, ctx.req.topk))
    ctx.meta["fusion"] = fusion_meta
    # merge_items 现在返回 (items, merge_meta)
    merged, merge_detail = merge_items(candidates, topk=max(1, len(candidates)))
    ctx.merged_items = merged
    ctx.meta["merge_detail"] = merge_detail


def step_truncate(ctx: SearchContext) -> None:
    """裁剪到 topk。"""

    if not ctx.merged_items:
        ctx.truncated_items = []
        return
    ctx.truncated_items = ctx.merged_items[: ctx.req.topk]


def step_rerank(ctx: SearchContext) -> None:
    """可插拔重排（默认 lexical），用于提升 topK 质量。"""

    if not ctx.merged_items:
        return
    reranked, meta = rerank_items(ctx.req, ctx.merged_items)
    ctx.merged_items = reranked
    ctx.meta["rerank"] = meta


def step_document_acl(ctx: SearchContext) -> None:
    """Post-retrieval document-level ACL filtering."""
    if not ctx.truncated_items:
        ctx.meta["document_acl"] = {"applied": False, "reason": "no items"}
        return

    try:
        rctx = get_request_context()
        actor = rctx.actor
        user_id = actor
        user_roles = set()
        role_raw = getattr(rctx, "role", "") or ""
        if role_raw:
            user_roles = {r.strip().lower() for r in role_raw.split(",") if r.strip()}
    except Exception:
        actor = ""
        user_id = ""
        user_roles = set()

    before_count = len(ctx.truncated_items)
    item_dicts = [it.model_dump() for it in ctx.truncated_items]
    filtered_dicts = filter_by_document_acl(
        item_dicts, actor=actor, user_roles=user_roles, user_id=user_id,
    )

    if len(filtered_dicts) < before_count:
        filtered_ids = {(d.get("doc_id"), d.get("chunk_id")) for d in filtered_dicts}
        ctx.truncated_items = [
            it for it in ctx.truncated_items
            if (it.doc_id, it.chunk_id) in filtered_ids
        ]

    ctx.meta["document_acl"] = {
        "applied": True,
        "before": before_count,
        "after": len(ctx.truncated_items),
        "removed": before_count - len(ctx.truncated_items),
    }


def step_score_stats(ctx: SearchContext) -> None:
    """输出 merge 统计信息。"""

    elapsed_ms = int((time.perf_counter() - ctx.start_time) * 1000)
    ctx.meta["merge"] = {
        "elapsed_ms": elapsed_ms,
        "sources": sorted(ctx.sources),
        "pre_merge_count": len(ctx.items),
        "filtered_count": len(ctx.filtered_items),
        "returned_count": len(ctx.truncated_items),
        "error_count": len(ctx.errors),
        "scores": _score_stats(ctx.truncated_items),
    }
    # pipeline 标识：用于灰度与回放对比
    ctx.meta.setdefault("pipeline", {})
    # pipeline_id 来自 pipeline SSOT 选择结果（通过 contextvar 设置）
    try:
        from .pipeline_context import get_pipeline

        p = get_pipeline()
        if p:
            ctx.meta["pipeline"]["id"] = p.id
            ctx.meta["pipeline"]["description"] = p.description
    except Exception:
        pass
    fusion_meta = ctx.meta.get("fusion")
    if isinstance(fusion_meta, dict):
        ctx.meta["pipeline"]["fusion"] = {
            "per_source_k": fusion_meta.get("per_source_k"),
            "alpha": fusion_meta.get("alpha"),
            "weights": fusion_meta.get("weights"),
        }
    rerank_meta = ctx.meta.get("rerank")
    if isinstance(rerank_meta, dict):
        ctx.meta["pipeline"]["rerank"] = rerank_meta


def build_search_workflow() -> SearchWorkflow:
    """默认检索工作流：对话感知 → 改写 → 召回 → 子查询补召 → 过滤 → 合并 → 重排 → 裁剪 → 统计。"""

    steps = [
        WorkflowStep("conversation_context", step_conversation_context),
        WorkflowStep("query_rewrite", step_query_rewrite),
        WorkflowStep("parallel_recall", step_parallel_recall),
        WorkflowStep("sub_query_recall", step_sub_query_recall),
        WorkflowStep("attribute_filter", step_attribute_filter),
        WorkflowStep("merge", step_merge),
        WorkflowStep("rerank", step_rerank),
        WorkflowStep("truncate", step_truncate),
        WorkflowStep("document_acl", step_document_acl),
        WorkflowStep("score_stats", step_score_stats),
    ]
    return SearchWorkflow(steps)
