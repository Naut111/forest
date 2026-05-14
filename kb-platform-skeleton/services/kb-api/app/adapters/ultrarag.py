from __future__ import annotations

"""
UltraRAG 检索适配层（可选引擎）。

职责：
- 将 UltraRAG 检索接口抽象为 KB 统一的 SearchItem 结构
- 支持 HTTP 与 MCP 两种模式，便于 A/B 对比与替换

生产化要点：
- 需要错误码分类、重试/熔断、缓存与依赖健康检查

TODO：
- 统一评分/去重策略与 Rerank 组件联动
- 增强返回 payload 的结构化抽取与可解释性字段
- 删除合规：支持删除文档/清理索引的适配接口
- 召回评测：输出评测所需的细粒度 meta
"""

import json
import logging
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests

from ..core.error_codes import KBUpstreamError, KBUpstreamTimeout
from ..core.models import SearchItem, SearchRequest
from ..core.utils import coerce_str, normalize_distance, normalize_score, sha256_text, truncate

LOGGER = logging.getLogger("kb.api.ultrarag")

DOC_ID_KEYS = ("doc_id", "document_id", "documentId", "file_id", "id", "source_id")
CHUNK_ID_KEYS = ("chunk_id", "segment_id", "chunkId", "segmentId", "id", "node_id")
TITLE_KEYS = ("title", "document_title", "doc_title", "document_name", "name")
URI_KEYS = ("uri", "url", "source", "source_uri", "document_url")
SCORE_KEYS = ("score", "similarity", "relevance")
DISTANCE_KEYS = ("distance", "dist")
QUOTE_KEYS = ("content", "text", "chunk", "passage")


@dataclass(frozen=True)
class UltraRagConfig:
    enabled: bool
    mode: str
    base_url: str
    auth_token: str
    auth_header: str
    auth_prefix: str
    timeout_sec: float
    max_concurrency: int
    dataset_map_path: str
    search_path: str
    search_query_key: str
    search_topk_key: str
    search_query_instruction_key: str
    search_collection_name_key: str
    mcp_base_url: str
    mcp_path: str
    mcp_tool_name: str
    mcp_query_key: str
    mcp_topk_key: str
    mcp_query_instruction_key: str
    mcp_collection_name_key: str


def load_config() -> UltraRagConfig:
    # 加载 UltraRAG 连接与检索配置
    import os

    def _env_bool(value: str, default: bool) -> bool:
        if value is None:
            return default
        return value.strip().lower() in {"1", "true", "yes", "y", "on"}

    return UltraRagConfig(
        enabled=_env_bool(os.getenv("ULTRARAG_ENABLED"), True),
        mode=(os.getenv("ULTRARAG_MODE", "http") or "http").strip().lower(),
        base_url=(os.getenv("ULTRARAG_BASE_URL", "http://127.0.0.1:19010") or "").rstrip("/"),
        auth_token=os.getenv("ULTRARAG_AUTH_TOKEN", "") or "",
        auth_header=os.getenv("ULTRARAG_AUTH_HEADER", "Authorization"),
        auth_prefix=os.getenv("ULTRARAG_AUTH_PREFIX", "Bearer"),
        timeout_sec=float(os.getenv("ULTRARAG_TIMEOUT_SEC", "15") or "15"),
        max_concurrency=int(os.getenv("ULTRARAG_MAX_CONCURRENCY", "4") or "4"),
        dataset_map_path=os.getenv("ULTRARAG_DATASET_MAP_PATH", "./configs/ultrarag_dataset_map.yaml") or "",
        search_path=os.getenv("ULTRARAG_SEARCH_PATH", "/search") or "",
        search_query_key=os.getenv("ULTRARAG_SEARCH_QUERY_KEY", "query_list"),
        search_topk_key=os.getenv("ULTRARAG_SEARCH_TOPK_KEY", "top_k"),
        search_query_instruction_key=os.getenv("ULTRARAG_SEARCH_QUERY_INSTRUCTION_KEY", "query_instruction"),
        search_collection_name_key=os.getenv("ULTRARAG_SEARCH_COLLECTION_KEY", "collection_name"),
        mcp_base_url=(os.getenv("ULTRARAG_MCP_BASE_URL", "") or "").rstrip("/"),
        mcp_path=os.getenv("ULTRARAG_MCP_PATH", "/mcp"),
        mcp_tool_name=os.getenv("ULTRARAG_MCP_TOOL_NAME", "retriever_search"),
        mcp_query_key=os.getenv("ULTRARAG_MCP_QUERY_KEY", "query_list"),
        mcp_topk_key=os.getenv("ULTRARAG_MCP_TOPK_KEY", "top_k"),
        mcp_query_instruction_key=os.getenv("ULTRARAG_MCP_QUERY_INSTRUCTION_KEY", "query_instruction"),
        mcp_collection_name_key=os.getenv("ULTRARAG_MCP_COLLECTION_KEY", "collection_name"),
    )


def _collect_dicts(obj: Any, depth: int = 2) -> List[Dict[str, Any]]:
    # 递归收集嵌套字典，便于字段兜底查找
    out: List[Dict[str, Any]] = []
    if not isinstance(obj, dict) or depth < 0:
        return out
    out.append(obj)
    if depth == 0:
        return out
    for v in obj.values():
        if isinstance(v, dict):
            out.extend(_collect_dicts(v, depth - 1))
        elif isinstance(v, list):
            for item in v:
                if isinstance(item, dict):
                    out.extend(_collect_dicts(item, depth - 1))
    return out


def _find_first(item: Dict[str, Any], keys: Iterable[str]) -> Optional[Any]:
    # 从候选 key 中按优先级取值
    dicts = _collect_dicts(item, depth=2)
    for k in keys:
        for d in dicts:
            if k in d:
                return d.get(k)
    return None


def _extract_score(item: Dict[str, Any]) -> float:
    # 统一分数计算（score/similarity 或 distance）
    raw_score = _find_first(item, SCORE_KEYS)
    if raw_score is not None:
        return normalize_score(raw_score)
    raw_dist = _find_first(item, DISTANCE_KEYS)
    if raw_dist is not None:
        return normalize_distance(raw_dist)
    return 0.0


def _make_hash(*parts: Optional[str]) -> str:
    # 生成稳定 hash
    text = "|".join([p or "" for p in parts])
    return sha256_text(text)


def _score_stats(items: List[SearchItem]) -> Dict[str, float]:
    # 计算分数统计
    scores = [item.score for item in items if isinstance(item.score, (int, float))]
    if not scores:
        return {"min": 0.0, "max": 0.0, "avg": 0.0}
    return {
        "min": round(float(min(scores)), 4),
        "max": round(float(max(scores)), 4),
        "avg": round(float(sum(scores)) / len(scores), 4),
    }


def _rank_score(index: int, total: int) -> float:
    # 生成基于排名的占位分
    if total <= 0:
        return 0.0
    if total == 1:
        return 1.0
    return round(1.0 - (index / total), 4)


def extract_items(payload: Any) -> List[Dict[str, Any]]:
    # 兼容多种响应结构抽取 items
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if not isinstance(payload, dict):
        return []
    for key in ("items", "data", "results", "hits", "chunks", "records"):
        val = payload.get(key)
        if isinstance(val, list):
            return [x for x in val if isinstance(x, dict)]
        if isinstance(val, dict):
            nested = val.get("items") or val.get("results") or val.get("hits") or val.get("chunks")
            if isinstance(nested, list):
                return [x for x in nested if isinstance(x, dict)]
    return []


def map_item(
    raw: Dict[str, Any],
    *,
    dataset_id: str,
    kb_namespace: str,
    include_quote: bool,
    quote_max_chars: int,
) -> SearchItem:
    # 将 UltraRAG 原始项映射为 SearchItem
    doc_id = coerce_str(_find_first(raw, DOC_ID_KEYS))
    chunk_id = coerce_str(_find_first(raw, CHUNK_ID_KEYS))
    title = coerce_str(_find_first(raw, TITLE_KEYS))
    uri = coerce_str(_find_first(raw, URI_KEYS))
    score = _extract_score(raw)

    quote = None
    if include_quote:
        quote = coerce_str(_find_first(raw, QUOTE_KEYS))
        quote = truncate(quote, quote_max_chars)

    if not doc_id:
        doc_id = _make_hash(title, uri, quote, dataset_id, kb_namespace)
    if not chunk_id:
        chunk_id = _make_hash(doc_id, quote, dataset_id)

    hash_value = _make_hash(doc_id, chunk_id, dataset_id, kb_namespace)

    return SearchItem(
        source="ultrarag",
        kb_namespace=kb_namespace,
        dataset_id=dataset_id,
        doc_id=doc_id,
        chunk_id=chunk_id,
        score=score,
        title=title,
        uri=uri,
        quote=quote,
        hash=hash_value,
        payload=raw,
    )


def load_dataset_map(path: str) -> Dict[str, Dict[str, str]]:
    # 读取 dataset 映射与入库参数
    if not path:
        return {}
    p = Path(path).expanduser()
    if not p.exists():
        return {}
    try:
        import yaml  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("Missing dependency: pyyaml") from exc
    raw: Dict[str, Any] = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    mapping = raw.get("dataset_map") or {}
    out: Dict[str, Dict[str, str]] = {}
    for dataset_id, cfg in mapping.items():
        if not isinstance(cfg, dict):
            continue
        ultrarag_dataset_id = str(cfg.get("ultrarag_dataset_id") or "").strip()
        ultrarag_collection = str(cfg.get("ultrarag_collection_name") or "").strip()
        corpus_path = str(cfg.get("corpus_path") or "").strip()
        index_command = str(cfg.get("index_command") or "").strip()
        index_workdir = str(cfg.get("index_workdir") or "").strip()
        kb_namespace = str(cfg.get("kb_namespace") or "").strip()
        collection_name = ultrarag_collection or ultrarag_dataset_id
        if collection_name and kb_namespace:
            out[str(dataset_id)] = {
                "collection_name": collection_name,
                "kb_namespace": kb_namespace,
                "corpus_path": corpus_path,
                "index_command": index_command,
                "index_workdir": index_workdir,
            }
    return out


class UltraRagClient:
    # 初始化 HTTP 客户端
    def __init__(self, config: UltraRagConfig) -> None:
        self._config = config

    # 构建请求头
    def _headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if self._config.auth_token:
            prefix = self._config.auth_prefix.strip()
            value = f"{prefix} {self._config.auth_token}".strip() if prefix else self._config.auth_token
            headers[self._config.auth_header] = value
        return headers

    def search(
        self,
        *,
        query: str,
        topk: int,
        query_instruction: str,
        collection_name: str,
    ) -> Dict[str, Any]:
        # 调用 HTTP 检索接口
        url = f"{self._config.base_url}{self._config.search_path}"
        payload = {
            self._config.search_query_key: [query],
            self._config.search_topk_key: max(1, topk),
            self._config.search_query_instruction_key: query_instruction,
            self._config.search_collection_name_key: collection_name,
        }
        resp = requests.post(url, json=payload, headers=self._headers(), timeout=self._config.timeout_sec)
        resp.raise_for_status()
        return resp.json()


class UltraRagMcpClient:
    # 初始化 MCP 客户端
    def __init__(self, config: UltraRagConfig) -> None:
        self._config = config

    # 构建 MCP 请求头
    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        token = self._config.auth_token.strip()
        if token:
            prefix = self._config.auth_prefix.strip()
            headers[self._config.auth_header] = f"{prefix} {token}".strip() if prefix else token
        return headers

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        # 调用 MCP tools/call
        payload = {
            "jsonrpc": "2.0",
            "id": uuid.uuid4().hex,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments},
        }
        url = f"{self._config.mcp_base_url}{self._config.mcp_path}"
        resp = requests.post(url, json=payload, headers=self._headers(), timeout=self._config.timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(data["error"])
        result = data.get("result") or {}
        if isinstance(result, dict):
            content = result.get("content")
            if isinstance(content, list) and content:
                first = content[0]
                if isinstance(first, dict) and first.get("text"):
                    text = first.get("text")
                    try:
                        return json.loads(text)
                    except Exception:
                        return {"text": text}
            return result
        return {"result": result}


def _map_retriever_passages(
    passages: List[str],
    *,
    dataset_id: str,
    kb_namespace: str,
    include_quote: bool,
    quote_max_chars: int,
    collection_name: str,
) -> List[SearchItem]:
    # 将 ret_psg 文本映射为 SearchItem 列表
    items: List[SearchItem] = []
    total = len(passages)
    for idx, text in enumerate(passages):
        quote = truncate(text, quote_max_chars) if include_quote else None
        doc_id = _make_hash(text, dataset_id, kb_namespace)
        chunk_id = _make_hash(doc_id, str(idx))
        items.append(
            SearchItem(
                source="ultrarag",
                kb_namespace=kb_namespace,
                dataset_id=dataset_id,
                doc_id=doc_id,
                chunk_id=chunk_id,
                score=_rank_score(idx, total),
                quote=quote,
                hash=_make_hash(doc_id, chunk_id, dataset_id, kb_namespace),
                payload={"passage": text, "rank": idx, "collection_name": collection_name},
            )
        )
    return items


def _classify_upstream_error(exc: Exception) -> Exception:
    if isinstance(exc, requests.Timeout):
        return KBUpstreamTimeout(f"ultrarag upstream timeout: {exc}")
    if isinstance(exc, requests.ConnectionError):
        return KBUpstreamError(f"ultrarag connection error: {exc}")
    if isinstance(exc, requests.HTTPError):
        return KBUpstreamError(f"ultrarag HTTP error: {exc}")
    return exc


def _observe_upstream(upstream: str, elapsed: float, ok: bool) -> None:
    try:
        from ..api.http import KB_UPSTREAM_DURATION, KB_UPSTREAM_REQUESTS
        KB_UPSTREAM_REQUESTS.labels(upstream=upstream, status="ok" if ok else "error").inc()
        KB_UPSTREAM_DURATION.labels(upstream=upstream).observe(elapsed)
    except Exception:  # noqa: BLE001
        pass


def search_ultrarag(req: SearchRequest) -> Tuple[List[SearchItem], List[str], Dict[str, Any]]:
    from ..core.resilience import get_circuit_breaker, retry_call

    start = time.perf_counter()
    config = load_config()
    items: List[SearchItem] = []
    errors: List[str] = []
    meta: Dict[str, Any] = {}

    if not config.enabled:
        errors.append("ultrarag is disabled by config")
        return items, errors, {"elapsed_ms": int((time.perf_counter() - start) * 1000)}
    if not config.base_url:
        errors.append("ultrarag base_url is empty")
        return items, errors, {"elapsed_ms": int((time.perf_counter() - start) * 1000)}

    cb = get_circuit_breaker("ultrarag")
    if cb.is_open:
        raise KBUpstreamError("ultrarag circuit breaker is open; upstream unavailable")

    mapping = load_dataset_map(config.dataset_map_path)
    client = UltraRagClient(config)
    mcp_client = UltraRagMcpClient(config)

    tasks: List[Tuple[str, str, str]] = []
    for dataset_id in req.dataset_ids:
        cfg = mapping.get(dataset_id)
        if cfg:
            collection_name = cfg["collection_name"]
            kb_namespace = cfg["kb_namespace"]
        else:
            errors.append(f"ultrarag dataset_id not mapped: {dataset_id}")
            continue
        tasks.append((dataset_id, collection_name, kb_namespace))

    def _search_one(dataset_id: str, collection_name: str, kb_namespace: str) -> Tuple[str, List[SearchItem], int]:
        if config.mode == "mcp":
            if not config.mcp_base_url:
                raise RuntimeError("ultrarag mcp_base_url is empty")
            args = {
                config.mcp_query_key: [req.query],
                config.mcp_topk_key: max(1, req.topk),
                config.mcp_query_instruction_key: "",
                config.mcp_collection_name_key: collection_name,
            }
            payload = retry_call(mcp_client.call_tool, config.mcp_tool_name, args)
        else:
            payload = retry_call(
                client.search,
                query=req.query,
                topk=req.topk,
                query_instruction="",
                collection_name=collection_name,
            )
        if isinstance(payload, dict) and isinstance(payload.get("ret_psg"), list):
            ret_psg = payload.get("ret_psg") or []
            passages = ret_psg[0] if ret_psg else []
            if isinstance(passages, list):
                mapped = _map_retriever_passages(
                    passages,
                    dataset_id=dataset_id,
                    kb_namespace=kb_namespace,
                    include_quote=req.include_quote,
                    quote_max_chars=req.quote_max_chars,
                    collection_name=collection_name,
                )
                if req.min_score > 0:
                    mapped = [item for item in mapped if item.score >= req.min_score]
                return dataset_id, mapped, len(passages)
        raw_items = extract_items(payload)
        mapped_items: List[SearchItem] = []
        for raw in raw_items:
            item = map_item(
                raw,
                dataset_id=dataset_id,
                kb_namespace=kb_namespace,
                include_quote=req.include_quote,
                quote_max_chars=req.quote_max_chars,
            )
            if item.score >= req.min_score:
                mapped_items.append(item)
        return dataset_id, mapped_items, len(raw_items)

    per_dataset: Dict[str, Dict[str, int]] = {}
    search_ok = True
    try:
        max_workers = max(1, min(len(tasks) if tasks else 1, max(1, config.max_concurrency)))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_map = {
                executor.submit(_search_one, dataset_id, collection_name, kb_namespace): dataset_id
                for dataset_id, collection_name, kb_namespace in tasks
            }
            for future in as_completed(future_map):
                dataset_id = future_map[future]
                mapped, raw_count = [], 0
                try:
                    dataset_id, mapped, raw_count = future.result()
                    per_dataset[dataset_id] = {"raw": raw_count, "returned": len(mapped)}
                    items.extend(mapped)
                except (KBUpstreamError, KBUpstreamTimeout):
                    search_ok = False
                    cb.record_failure()
                    raise
                except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
                    search_ok = False
                    cb.record_failure()
                    raise _classify_upstream_error(exc) from exc
                except Exception as exc:  # noqa: BLE001
                    search_ok = False
                    cb.record_failure()
                    errors.append(f"ultrarag search failed: dataset_id={dataset_id} err={exc}")
    except (KBUpstreamError, KBUpstreamTimeout):
        raise
    except Exception as exc:  # noqa: BLE001
        search_ok = False
        errors.append(f"ultrarag search failed: {exc}")

    if search_ok:
        cb.record_success()
    _observe_upstream("ultrarag", time.perf_counter() - start, search_ok)

    items.sort(key=lambda x: x.score, reverse=True)
    items = items[: req.topk]
    total_raw = sum(value.get("raw", 0) for value in per_dataset.values()) if per_dataset else len(items)
    meta = {
        "elapsed_ms": int((time.perf_counter() - start) * 1000),
        "dataset_count": {"requested": len(req.dataset_ids), "mapped": len(tasks)},
        "request": {"topk": req.topk, "min_score": req.min_score, "include_quote": req.include_quote},
        "counts": {"raw": total_raw, "returned": len(items), "per_dataset": per_dataset},
        "scores": _score_stats(items),
    }
    return items, errors, meta
