from __future__ import annotations

"""检索结果合并与去重（企业级）。

职责：
- 基于 hash 或 doc/chunk 唯一键去重
- doc-level collapse：同文档结果聚合后选代表
- 相邻 chunk 抑制：同文档 chunk_order 相邻的只保留最高分
- quote 指纹去重：前缀相同的 chunk 只保留一个
- 多源加权融合与归一化
"""

import os
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

from .models import SearchItem
from .pipeline_context import get_pipeline


def _dedup_key(item: SearchItem) -> str:
    return item.hash or f"{item.source}:{item.doc_id}:{item.chunk_id}"


def _doc_key(item: SearchItem) -> str:
    return f"{item.dataset_id}:{item.doc_id}"


def _chunk_order(item: SearchItem) -> Optional[int]:
    payload = item.payload if isinstance(item.payload, dict) else {}
    identity = payload.get("_kb_identity") or {}
    order = identity.get("chunk_order")
    if order is not None:
        try:
            return int(order)
        except (TypeError, ValueError):
            return None
    return None


def _quote_fingerprint(item: SearchItem, prefix_chars: int) -> str:
    text = (item.quote or item.title or "").strip().lower()
    if not text:
        return ""
    return text[: max(16, prefix_chars)]


def _parse_source_weights(text: str) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for part in (text or "").split(","):
        part = part.strip()
        if not part or "=" not in part:
            continue
        k, v = part.split("=", 1)
        k, v = k.strip(), v.strip()
        if not k:
            continue
        try:
            out[k] = float(v)
        except ValueError:
            continue
    return out


def _fusion_config() -> Tuple[int, float, Dict[str, float]]:
    mult = 3
    raw_mult = (os.getenv("KB_FUSION_PER_SOURCE_TOPK_MULTIPLIER", "") or "").strip()
    if raw_mult:
        try:
            mult = int(raw_mult)
        except ValueError:
            mult = 3
    mult = max(1, min(mult, 20))

    alpha = 0.7
    raw_alpha = (os.getenv("KB_FUSION_ALPHA", "") or "").strip()
    if raw_alpha:
        try:
            alpha = float(raw_alpha)
        except ValueError:
            alpha = 0.7
    alpha = max(0.0, min(alpha, 1.0))

    weights = {"ragflow": 1.0, "ultrarag": 0.95, "mcp": 0.6}
    weights.update(_parse_source_weights(os.getenv("KB_SOURCE_WEIGHTS", "") or ""))

    p = get_pipeline()
    if p and isinstance(p.fusion, dict):
        fusion: Dict[str, Any] = p.fusion
        if isinstance(fusion.get("per_source_topk_multiplier"), int):
            mult = int(fusion["per_source_topk_multiplier"])
        elif isinstance(fusion.get("per_source_topk_multiplier"), (float, str)):
            try:
                mult = int(float(fusion["per_source_topk_multiplier"]))
            except Exception:
                pass
        mult = max(1, min(mult, 20))

        if isinstance(fusion.get("alpha"), (int, float, str)):
            try:
                alpha = float(fusion["alpha"])
            except Exception:
                pass
        alpha = max(0.0, min(alpha, 1.0))

        sw = fusion.get("source_weights")
        if isinstance(sw, dict):
            for k, v in sw.items():
                try:
                    weights[str(k)] = float(v)
                except Exception:
                    continue
    return mult, alpha, weights


def _merge_policy() -> Dict[str, Any]:
    max_per_doc = int(os.getenv("KB_MERGE_MAX_PER_DOC", "2") or "2")
    quote_prefix_chars = int(os.getenv("KB_MERGE_QUOTE_PREFIX_CHARS", "80") or "80")
    adjacent_chunk_gap = int(os.getenv("KB_MERGE_ADJACENT_CHUNK_GAP", "1") or "1")
    enable_doc_collapse = (os.getenv("KB_MERGE_DOC_COLLAPSE", "true") or "true").strip().lower() in {"1", "true", "yes"}
    max_per_doc = max(1, min(max_per_doc, 10))
    quote_prefix_chars = max(16, min(quote_prefix_chars, 300))
    adjacent_chunk_gap = max(0, min(adjacent_chunk_gap, 5))

    p = get_pipeline()
    if p and isinstance(p.fusion, dict):
        fusion: Dict[str, Any] = p.fusion
        if fusion.get("max_per_doc") is not None:
            try:
                max_per_doc = int(float(fusion["max_per_doc"]))
            except Exception:
                pass
        if fusion.get("quote_prefix_chars") is not None:
            try:
                quote_prefix_chars = int(float(fusion["quote_prefix_chars"]))
            except Exception:
                pass
        if fusion.get("adjacent_chunk_gap") is not None:
            try:
                adjacent_chunk_gap = int(float(fusion["adjacent_chunk_gap"]))
            except Exception:
                pass
        if fusion.get("doc_collapse") is not None:
            enable_doc_collapse = bool(fusion["doc_collapse"])
        max_per_doc = max(1, min(max_per_doc, 10))
        quote_prefix_chars = max(16, min(quote_prefix_chars, 300))
        adjacent_chunk_gap = max(0, min(adjacent_chunk_gap, 5))
    return {
        "max_per_doc": max_per_doc,
        "quote_prefix_chars": quote_prefix_chars,
        "adjacent_chunk_gap": adjacent_chunk_gap,
        "doc_collapse": enable_doc_collapse,
    }


def fuse_inplace(items: List[SearchItem], *, topk: int) -> Tuple[List[SearchItem], Dict[str, object]]:
    """选择每源 topK 并做可比归一化，返回用于 merge 的候选集合。

    不同 source 的原始 score 标度不一致，不能直接混排；
    先按 source 取 topK（避免单源压制），再做归一化与加权融合。
    """

    mult, alpha, weights = _fusion_config()
    per_source_k = max(1, topk * mult)

    by_source: Dict[str, List[SearchItem]] = {}
    for item in items:
        by_source.setdefault(item.source, []).append(item)

    stats: Dict[str, object] = {"alpha": alpha, "per_source_k": per_source_k, "weights": dict(weights)}
    per_source_stats: Dict[str, Dict[str, object]] = {}
    kept: List[SearchItem] = []

    for source, group in by_source.items():
        group.sort(key=lambda x: x.score, reverse=True)
        trimmed = group[:per_source_k]
        if not trimmed:
            continue
        kept.extend(trimmed)
        scores = [float(x.score) for x in trimmed]
        s_min, s_max = min(scores), max(scores)
        denom = (s_max - s_min) if (s_max - s_min) > 1e-9 else 0.0
        w = float(weights.get(source, 1.0))
        for idx, item in enumerate(trimmed):
            orig = float(item.score)
            norm = 1.0 if denom == 0.0 else (orig - s_min) / denom
            rank_score = 1.0 if len(trimmed) == 1 else (1.0 - (idx / (len(trimmed) - 1)))
            fused = w * (alpha * norm + (1.0 - alpha) * rank_score)
            payload = item.payload if isinstance(item.payload, dict) else {}
            payload = dict(payload)
            payload["_kb_fusion"] = {
                "source": source,
                "orig_score": round(orig, 6),
                "norm_score": round(float(norm), 6),
                "rank_score": round(float(rank_score), 6),
                "source_weight": round(float(w), 6),
                "fused_score": round(float(fused), 6),
            }
            item.payload = payload
            item.score = round(float(fused), 6)
        per_source_stats[source] = {
            "input_count": len(group),
            "used_count": len(trimmed),
            "score_min": round(float(s_min), 6),
            "score_max": round(float(s_max), 6),
            "weight": w,
        }

    stats["per_source"] = per_source_stats
    return kept, stats


def _suppress_adjacent_chunks(
    items: List[SearchItem],
    gap: int,
) -> Tuple[List[SearchItem], Dict[str, object]]:
    """同文档中 chunk_order 差值 <= gap 的相邻 chunk，只保留分数最高的。

    策略：按 doc_key 分组 -> 按 chunk_order 排序 -> 贪心选取不相邻的 chunk。
    """
    if gap <= 0:
        return items, {"adjacent_suppression": "off"}

    by_doc: Dict[str, List[SearchItem]] = {}
    no_order: List[SearchItem] = []
    for item in items:
        order = _chunk_order(item)
        if order is None:
            no_order.append(item)
        else:
            by_doc.setdefault(_doc_key(item), []).append(item)

    kept: List[SearchItem] = list(no_order)
    suppressed_count = 0

    for doc_key, group in by_doc.items():
        group.sort(key=lambda x: float(x.score), reverse=True)
        accepted_orders: List[int] = []
        for item in group:
            order = _chunk_order(item)
            if order is None:
                kept.append(item)
                continue
            is_adjacent = any(abs(order - ao) <= gap for ao in accepted_orders)
            if is_adjacent:
                suppressed_count += 1
                payload = item.payload if isinstance(item.payload, dict) else {}
                payload = dict(payload)
                payload["_kb_adjacent_suppressed"] = True
                item.payload = payload
                continue
            accepted_orders.append(order)
            kept.append(item)

    kept.sort(key=lambda x: float(x.score), reverse=True)
    return kept, {
        "adjacent_suppression": "on",
        "gap": gap,
        "suppressed_count": suppressed_count,
    }


def _doc_level_collapse(
    items: List[SearchItem],
    max_per_doc: int,
) -> Tuple[List[SearchItem], Dict[str, object]]:
    """Doc-level collapse：同文档最多保留 max_per_doc 个 chunk，取分数最高的。

    与后续 merge_items 的 max_per_doc 不同，此步在更早阶段裁剪候选集，
    减少后续 rerank 的计算量。
    """
    doc_counts: Dict[str, int] = {}
    collapsed: List[SearchItem] = []
    collapsed_count = 0

    for item in items:
        dk = _doc_key(item)
        cnt = doc_counts.get(dk, 0)
        if cnt >= max_per_doc:
            collapsed_count += 1
            continue
        doc_counts[dk] = cnt + 1
        collapsed.append(item)

    return collapsed, {
        "doc_collapse": True,
        "max_per_doc": max_per_doc,
        "collapsed_count": collapsed_count,
    }


def merge_items(*groups: Iterable[SearchItem], topk: int) -> Tuple[List[SearchItem], Dict[str, object]]:
    """合并多源结果：hash 去重 -> 相邻 chunk 抑制 -> doc collapse -> quote 指纹去重。"""
    best: Dict[str, SearchItem] = {}
    for group in groups:
        for item in group:
            key = _dedup_key(item)
            prev = best.get(key)
            if prev is None or float(item.score) > float(prev.score):
                best[key] = item
    items = list(best.values())
    items.sort(key=lambda x: float(x.score), reverse=True)

    policy = _merge_policy()
    max_per_doc = int(policy["max_per_doc"])
    quote_prefix_chars = int(policy["quote_prefix_chars"])
    adjacent_chunk_gap = int(policy["adjacent_chunk_gap"])
    enable_doc_collapse = bool(policy["doc_collapse"])

    merge_meta: Dict[str, object] = {
        "pre_dedup_count": len(items),
        "policy": policy,
    }

    # 相邻 chunk 抑制
    items, adj_meta = _suppress_adjacent_chunks(items, adjacent_chunk_gap)
    merge_meta["adjacent"] = adj_meta

    # doc-level collapse（早期裁剪，用更宽松的倍数）
    if enable_doc_collapse:
        collapse_limit = max(max_per_doc, max_per_doc * 2)
        items, collapse_meta = _doc_level_collapse(items, collapse_limit)
        merge_meta["collapse"] = collapse_meta

    # quote 指纹去重 + 最终 max_per_doc 控制
    doc_counts: Dict[str, int] = {}
    doc_fingerprints: Dict[str, Set[str]] = {}
    merged: List[SearchItem] = []

    for item in items:
        doc_key = _doc_key(item)
        seen_for_doc = doc_counts.get(doc_key, 0)
        if seen_for_doc >= max_per_doc:
            continue

        fp = _quote_fingerprint(item, quote_prefix_chars)
        if fp:
            seen_fp = doc_fingerprints.setdefault(doc_key, set())
            if fp in seen_fp:
                continue
            seen_fp.add(fp)

        doc_counts[doc_key] = seen_for_doc + 1
        payload = item.payload if isinstance(item.payload, dict) else {}
        payload = dict(payload)
        payload["_kb_merge"] = {
            "doc_key": doc_key,
            "doc_rank": doc_counts[doc_key],
            "max_per_doc": max_per_doc,
        }
        item.payload = payload
        merged.append(item)
        if len(merged) >= topk:
            break

    merge_meta["final_count"] = len(merged)
    return merged, merge_meta
