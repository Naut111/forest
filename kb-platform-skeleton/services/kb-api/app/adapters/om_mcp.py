from __future__ import annotations

"""OpenMetadata OM_MCP 适配层。

职责：
- 封装 OpenMetadata MCP 的 JSON-RPC tools/call 调用，统一字段映射与可选详情/血缘补充

生产化要点：
- 统一错误码语义、超时/重试、并发与限流

TODO：
- 引入缓存与结构化日志指标，完善可观测性
- 多租户权限字段映射与审计输出
- 召回评测：补齐结构化结果的评测字段
"""

import json
import logging
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

import requests

from ..core.config import McpConfig, load_config
from ..core.models import SearchItem, SearchRequest
from ..core.registry import get_mcp_dataset_id
from ..core.utils import coerce_str, sha256_text, truncate

LOGGER = logging.getLogger("kb.api.om_mcp")


class OmMcpClient:
    def __init__(self, config: McpConfig) -> None:
        self._config = config

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        token = self._config.auth_token.strip()
        if token:
            prefix = self._config.auth_prefix.strip()
            headers["Authorization"] = f"{prefix} {token}".strip() if prefix else token
        return headers

    def _call(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        payload = {
            "jsonrpc": "2.0",
            "id": uuid.uuid4().hex,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments},
        }
        url = f"{self._config.base_url}/mcp"
        resp = requests.post(url, json=payload, headers=self._headers(), timeout=self._config.timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(data["error"])
        result = data.get("result") or {}
        content = result.get("content") or []
        if content and isinstance(content, list):
            first = content[0] if content else None
            if isinstance(first, dict) and first.get("text"):
                text = first.get("text")
                try:
                    return json.loads(text)
                except Exception:
                    return {"text": text}
        return result if isinstance(result, dict) else {"result": result}

    def search_metadata(self, *, query: str, query_filter: str, size: int, fields: str) -> Dict[str, Any]:
        arguments: Dict[str, Any] = {
            "query": query,
            "queryFilter": query_filter,
            "size": size,
            "from": 0,
            "fields": fields,
            "include_deleted": False,
        }
        auth_value = self._headers().get("Authorization")
        if auth_value:
            arguments["Authorization"] = auth_value
        return self._call("search_metadata", arguments)

    def get_entity_details(self, *, entity_type: str, fqn: str) -> Dict[str, Any]:
        arguments: Dict[str, Any] = {"entity_type": entity_type, "fqn": fqn}
        auth_value = self._headers().get("Authorization")
        if auth_value:
            arguments["Authorization"] = auth_value
        return self._call("get_entity_details", arguments)

    def get_entity_lineage(
        self, *, entity_type: str, fqn: str, upstream_depth: int, downstream_depth: int
    ) -> Dict[str, Any]:
        arguments: Dict[str, Any] = {
            "entity_type": entity_type,
            "fqn": fqn,
            "upstream_depth": upstream_depth,
            "downstream_depth": downstream_depth,
        }
        auth_value = self._headers().get("Authorization")
        if auth_value:
            arguments["Authorization"] = auth_value
        return self._call("get_entity_lineage", arguments)


def _build_query_filter(query: str) -> str:
    return json.dumps({"query": {"query_string": {"query": query}}})


def _extract_results(payload: Any) -> List[Dict[str, Any]]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if not isinstance(payload, dict):
        return []
    for key in ("results", "data", "items", "hits"):
        val = payload.get(key)
        if isinstance(val, list):
            return [x for x in val if isinstance(x, dict)]
        if isinstance(val, dict):
            nested = val.get("results") or val.get("items") or val.get("hits") or val.get("data")
            if isinstance(nested, list):
                return [x for x in nested if isinstance(x, dict)]
    return []


def _extract_summary(payload: Dict[str, Any]) -> Dict[str, Any]:
    summary: Dict[str, Any] = {}
    for key in ("totalFound", "returnedCount", "query", "hasMore", "message", "aggregations"):
        if key in payload:
            summary[key] = payload.get(key)
    return summary


def _make_hash(*parts: Optional[str]) -> str:
    text = "|".join([p or "" for p in parts])
    return sha256_text(text)


def _score_for_rank(rank: int, config: McpConfig) -> float:
    score = max(0.0, config.score_base - (rank * config.score_decay))
    return min(1.0, score)


def _score_stats(items: List[SearchItem]) -> Dict[str, float]:
    scores = [item.score for item in items if isinstance(item.score, (int, float))]
    if not scores:
        return {"min": 0.0, "max": 0.0, "avg": 0.0}
    return {
        "min": round(float(min(scores)), 4),
        "max": round(float(max(scores)), 4),
        "avg": round(float(sum(scores)) / len(scores), 4),
    }


def search_om_mcp(req: SearchRequest) -> Tuple[List[SearchItem], List[str], Dict[str, Any]]:
    start = time.perf_counter()
    config = load_config().mcp
    client = OmMcpClient(config)
    errors: List[str] = []
    meta: Dict[str, Any] = {}

    # 强制门禁：只有显式授权 OM dataset 才允许走 mcp source
    mcp_dataset_id = get_mcp_dataset_id()
    if mcp_dataset_id not in set(req.dataset_ids):
        errors.append(f"om_mcp dataset not allowed (missing in dataset_ids): {mcp_dataset_id}")
        meta["quality"] = {
            "elapsed_ms": int((time.perf_counter() - start) * 1000),
            "returned_count": 0,
            "scores": {"min": 0.0, "max": 0.0, "avg": 0.0},
        }
        return [], errors, meta

    try:
        payload = client.search_metadata(
            query=req.query,
            query_filter=_build_query_filter(req.query),
            size=req.topk,
            fields=config.fields,
        )
    except Exception as exc:  # noqa: BLE001
        errors.append(f"om_mcp search_metadata failed: {exc}")
        meta["quality"] = {
            "elapsed_ms": int((time.perf_counter() - start) * 1000),
            "returned_count": 0,
            "scores": {"min": 0.0, "max": 0.0, "avg": 0.0},
        }
        return [], errors, meta

    results = _extract_results(payload)
    meta = _extract_summary(payload)
    if not results:
        meta["quality"] = {
            "elapsed_ms": int((time.perf_counter() - start) * 1000),
            "returned_count": 0,
            "scores": {"min": 0.0, "max": 0.0, "avg": 0.0},
        }
        return [], errors, meta

    enrich_targets = results[: max(0, config.enrich_limit)]
    enrich_map: Dict[str, Dict[str, Any]] = {}

    def _enrich_one(item: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        entity_type = coerce_str(item.get("entityType")) or ""
        fqn = coerce_str(item.get("fullyQualifiedName")) or ""
        if not (entity_type and fqn):
            return "", {}
        out: Dict[str, Any] = {}
        if config.enrich_details:
            out["entity_details"] = client.get_entity_details(entity_type=entity_type, fqn=fqn)
        if config.enrich_lineage:
            out["entity_lineage"] = client.get_entity_lineage(
                entity_type=entity_type,
                fqn=fqn,
                upstream_depth=config.lineage_upstream_depth,
                downstream_depth=config.lineage_downstream_depth,
            )
        return f"{entity_type}:{fqn}", out

    if config.enrich_details or config.enrich_lineage:
        max_workers = max(1, min(len(enrich_targets), max(1, config.max_concurrency)))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_map = {executor.submit(_enrich_one, item): item for item in enrich_targets}
            for future in as_completed(future_map):
                try:
                    key, data = future.result()
                    if key and data:
                        enrich_map[key] = data
                except Exception as exc:  # noqa: BLE001
                    errors.append(f"om_mcp enrich failed: {exc}")

    items: List[SearchItem] = []
    for idx, item in enumerate(results):
        entity_type = coerce_str(item.get("entityType"))
        fqn = coerce_str(item.get("fullyQualifiedName"))
        title = coerce_str(item.get("displayName")) or coerce_str(item.get("name"))
        uri = coerce_str(item.get("href"))
        description = coerce_str(item.get("description"))
        quote = truncate(description, req.quote_max_chars) if req.include_quote else None
        score = _score_for_rank(idx, config)
        doc_id = fqn or coerce_str(item.get("name")) or _make_hash(title, uri)
        chunk_id = entity_type or "entity"
        hash_value = _make_hash(doc_id, chunk_id, "om_mcp")
        payload_data: Dict[str, Any] = {"result": item}
        enrich_key = f"{entity_type}:{fqn}" if entity_type and fqn else ""
        if enrich_key and enrich_key in enrich_map:
            payload_data.update(enrich_map[enrich_key])
        items.append(
            SearchItem(
                source="mcp",
                kb_namespace="om.metadata",
                dataset_id=mcp_dataset_id,
                doc_id=doc_id,
                chunk_id=chunk_id,
                score=score,
                title=title,
                uri=uri,
                quote=quote,
                hash=hash_value,
                entity_type=entity_type,
                fqn=fqn,
                payload=payload_data,
            )
        )

    meta["quality"] = {
        "elapsed_ms": int((time.perf_counter() - start) * 1000),
        "returned_count": len(items),
        "scores": _score_stats(items),
        "enriched_count": len(enrich_map),
    }
    meta["request"] = {"topk": req.topk, "include_quote": req.include_quote}
    return items, errors, meta
