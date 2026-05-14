from __future__ import annotations

"""
RAGFlow 文档检索适配层。

职责：
- 统一处理 RAGFlow 的鉴权、请求参数和超时配置
- 将 RAGFlow 原始响应映射为 KB 统一的 SearchItem 结构
- 支持两种检索路径：
  1) /api/v1/retrieval（推荐，跨 dataset_ids）
  2) /api/v1/datasets/{dataset_id}/search（兼容旧接口）

生产化要点：
- 需要错误码分类、重试/熔断、缓存与依赖健康检查

TODO：
- doc_aggs/统计回传到 meta，quote 优先 highlight
- 增加结构化日志与 metrics（延迟、命中数、失败原因）
- 删除合规：支持删除文档/清理索引的适配接口
- 召回评测：输出评测所需的细粒度 meta
"""

import json
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests

from ..core.error_codes import KBUpstreamError, KBUpstreamTimeout
from ..core.models import SearchItem, SearchRequest
from ..core.pipeline_context import get_pipeline
from ..core.utils import coerce_str, normalize_distance, normalize_score, sha256_text, truncate

LOGGER = logging.getLogger("kb.api.ragflow")

# ---- 字段归一化（兼容多版本响应） ----
DOC_ID_KEYS = ("doc_id", "document_id", "documentId", "docId", "file_id", "fileId", "source_id", "sourceId")
CHUNK_ID_KEYS = ("chunk_id", "segment_id", "chunkId", "segmentId", "node_id", "nodeId", "id")
TITLE_KEYS = ("title", "document_title", "doc_title", "document_name", "name")
URI_KEYS = ("uri", "url", "source", "source_uri", "document_url")
SCORE_KEYS = ("score", "similarity", "relevance")
DISTANCE_KEYS = ("distance", "dist")
QUOTE_KEYS = ("content", "text", "chunk", "passage")
CHUNK_ORDER_KEYS = ("chunk_index", "chunk_idx", "segment_index", "index", "idx", "position", "order")
DOC_KEYWORD_KEYS = ("document_keyword", "doc_keyword", "keywords", "document_keywords")


@dataclass(frozen=True)
class RagflowConfig:
    # 连接与鉴权配置
    base_url: str
    user: str
    password: str
    token: str
    # 请求与并发控制
    timeout_sec: float
    upload_timeout_sec: float
    dataset_timeout_sec: float
    max_concurrency: int
    verify_tls: bool
    dataset_map_path: str
    # 请求参数映射（方便适配不同版本 API 字段）
    search_url_template: str
    search_query_key: str
    search_dataset_ids_key: str
    search_topk_key: str
    search_min_score_key: str
    search_include_content_key: str
    search_quote_key: str
    search_page_key: str
    search_page_size_key: str
    search_keyword_key: str
    search_highlight_key: str
    # 入库轮询控制
    ingest_poll_interval_sec: float
    ingest_poll_max_attempts: int
    # 登录获取 token（当未显式配置 token 时）
    auth_path: str
    auth_payload_json: str
    token_header: str
    token_prefix: str
    # Cookie 认证支持
    auth_type: str = "token"
    session_cookie: str = ""


def load_config() -> RagflowConfig:
    # 从环境变量加载配置，提供稳定默认值
    import os
    timeout_sec = float(os.getenv("RAGFLOW_TIMEOUT_SEC", "15") or "15")
    upload_timeout_sec = float(os.getenv("RAGFLOW_UPLOAD_TIMEOUT_SEC", "") or "0") or timeout_sec
    
    # 支持 Cookie 认证
    auth_type = os.getenv("RAGFLOW_AUTH_TYPE", "token").strip().lower()
    session_cookie = ""
    if auth_type == "cookie":
        session_cookie = os.getenv("RAGFLOW_SESSION_COOKIE", "") or ""
    
    return RagflowConfig(
        base_url=(os.getenv("RAGFLOW_BASE_URL", "http://127.0.0.1:32657") or "").rstrip("/"),
        user=os.getenv("RAGFLOW_USER", "") or "",
        password=os.getenv("RAGFLOW_PASSWORD", "") or "",
        token=os.getenv("RAGFLOW_TOKEN", "") or "",
        timeout_sec=timeout_sec,
        upload_timeout_sec=upload_timeout_sec,
        dataset_timeout_sec=float(os.getenv("RAGFLOW_DATASET_TIMEOUT_SEC", "15") or "15"),
        max_concurrency=int(os.getenv("RAGFLOW_MAX_CONCURRENCY", "4") or "4"),
        verify_tls=(os.getenv("RAGFLOW_VERIFY_TLS", "true").lower() == "true"),
        dataset_map_path=os.getenv("RAGFLOW_DATASET_MAP_PATH", "./configs/ragflow_dataset_map.yaml") or "",
        search_url_template=os.getenv("RAGFLOW_SEARCH_URL_TEMPLATE", "/api/v1/retrieval"),
        search_query_key=os.getenv("RAGFLOW_SEARCH_QUERY_KEY", "question"),
        search_dataset_ids_key=os.getenv("RAGFLOW_SEARCH_DATASET_IDS_KEY", "dataset_ids"),
        search_topk_key=os.getenv("RAGFLOW_SEARCH_TOPK_KEY", "top_k"),
        search_min_score_key=os.getenv("RAGFLOW_SEARCH_MIN_SCORE_KEY", "similarity_threshold"),
        search_include_content_key=os.getenv("RAGFLOW_SEARCH_INCLUDE_CONTENT_KEY", "include_content"),
        search_quote_key=os.getenv("RAGFLOW_SEARCH_QUOTE_KEY", "content"),
        search_page_key=os.getenv("RAGFLOW_SEARCH_PAGE_KEY", "page"),
        search_page_size_key=os.getenv("RAGFLOW_SEARCH_PAGE_SIZE_KEY", "page_size"),
        search_keyword_key=os.getenv("RAGFLOW_SEARCH_KEYWORD_KEY", "keyword"),
        search_highlight_key=os.getenv("RAGFLOW_SEARCH_HIGHLIGHT_KEY", "highlight"),
        auth_path=os.getenv("RAGFLOW_AUTH_PATH", "/api/v1/auth/login"),
        auth_payload_json=os.getenv("RAGFLOW_AUTH_PAYLOAD_JSON", ""),
        token_header=os.getenv("RAGFLOW_TOKEN_HEADER", "Authorization"),
        token_prefix=os.getenv("RAGFLOW_TOKEN_PREFIX", "Bearer"),
        ingest_poll_interval_sec=float(os.getenv("RAGFLOW_INGEST_POLL_INTERVAL_SEC", "2") or "2"),
        ingest_poll_max_attempts=int(os.getenv("RAGFLOW_INGEST_POLL_MAX_ATTEMPTS", "120") or "120"),
        # Cookie 认证支持
        auth_type=auth_type,
        session_cookie=session_cookie,
    )


def _collect_dicts(obj: Any, depth: int = 2) -> List[Dict[str, Any]]:
    # 递归收集嵌套 dict，便于后续字段兜底查找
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
    # 按优先级从多个 key 中查找第一个有效字段
    dicts = _collect_dicts(item, depth=2)
    for k in keys:
        for d in dicts:
            if k in d:
                return d.get(k)
    return None


def _extract_score(item: Dict[str, Any]) -> float:
    # 统一分数：优先 score/similarity，否则用 distance 归一化
    raw_score = _find_first(item, SCORE_KEYS)
    if raw_score is not None:
        return normalize_score(raw_score)
    raw_dist = _find_first(item, DISTANCE_KEYS)
    if raw_dist is not None:
        return normalize_distance(raw_dist)
    return 0.0


def _make_hash(*parts: Optional[str]) -> str:
    # 用于兜底生成 doc_id/chunk_id/hash
    text = "|".join([p or "" for p in parts])
    return sha256_text(text)


def _recall_candidate_topk(topk: int) -> int:
    """
    Ragflow 召回侧放大候选集，避免 adapter 过早截断导致后续 merge/rerank 无候选可选。
    """
    raw_mult = (os.getenv("KB_RAGFLOW_RECALL_MULTIPLIER", "4") or "4").strip()
    raw_cap = (os.getenv("KB_RAGFLOW_MAX_CANDIDATES", "50") or "50").strip()
    try:
        mult = int(float(raw_mult))
    except ValueError:
        mult = 4
    try:
        cap = int(float(raw_cap))
    except ValueError:
        cap = 50
    mult = max(1, min(mult, 20))
    cap = max(topk, min(cap, 500))
    return min(cap, max(topk, topk * mult))


def _score_stats(items: List[SearchItem]) -> Dict[str, float]:
    scores = [item.score for item in items if isinstance(item.score, (int, float))]
    if not scores:
        return {"min": 0.0, "max": 0.0, "avg": 0.0}
    return {
        "min": round(float(min(scores)), 4),
        "max": round(float(max(scores)), 4),
        "avg": round(float(sum(scores)) / len(scores), 4),
    }


def extract_items(payload: Any) -> List[Dict[str, Any]]:
    # 兼容不同响应结构：items/results/hits/chunks 等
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
    # 将 Ragflow 原始 chunk 映射为统一 SearchItem
    doc_id = coerce_str(_find_first(raw, DOC_ID_KEYS))
    chunk_id = coerce_str(_find_first(raw, CHUNK_ID_KEYS))
    title = coerce_str(_find_first(raw, TITLE_KEYS))
    uri = coerce_str(_find_first(raw, URI_KEYS))
    score = _extract_score(raw)
    payload = dict(raw)

    # quote 仅在 include_quote 时返回，避免无谓传输
    quote = None
    if include_quote:
        quote = coerce_str(_find_first(raw, QUOTE_KEYS))
        quote = truncate(quote, quote_max_chars)

    if not doc_id:
        doc_id = _make_hash(title, uri, quote, dataset_id, kb_namespace)
    if not chunk_id:
        chunk_id = _make_hash(doc_id, quote, dataset_id)

    hash_value = _make_hash(doc_id, chunk_id, dataset_id, kb_namespace)
    chunk_order_raw = _find_first(raw, CHUNK_ORDER_KEYS)
    chunk_order: Optional[int] = None
    if chunk_order_raw is not None:
        try:
            chunk_order = int(float(str(chunk_order_raw)))
        except (TypeError, ValueError):
            chunk_order = None
    if not title:
        title = coerce_str(_find_first(raw, DOC_KEYWORD_KEYS))

    payload["_kb_identity"] = {
        "doc_key": f"{dataset_id}:{doc_id}",
        "chunk_key": f"{dataset_id}:{doc_id}:{chunk_id}",
        "chunk_order": chunk_order,
        "title": title,
    }

    return SearchItem(
        source="ragflow",
        kb_namespace=kb_namespace,
        dataset_id=dataset_id,
        doc_id=doc_id,
        chunk_id=chunk_id,
        score=score,
        title=title,
        uri=uri,
        quote=quote,
        hash=hash_value,
        payload=payload,
    )


def load_dataset_map(path: str) -> Dict[str, Dict[str, str]]:
    # 读取 KB dataset_id -> ragflow_dataset_id + kb_namespace 的映射表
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
        ragflow_dataset_id = str(cfg.get("ragflow_dataset_id") or "").strip()
        kb_namespace = str(cfg.get("kb_namespace") or "").strip()
        if ragflow_dataset_id and kb_namespace:
            out[str(dataset_id)] = {
                "ragflow_dataset_id": ragflow_dataset_id,
                "kb_namespace": kb_namespace,
            }
    return out


def build_auth_payload(config: RagflowConfig) -> Dict[str, Any]:
    # 支持自定义登录 payload（模板变量替换）
    import json

    if config.auth_payload_json:
        text = config.auth_payload_json
        text = text.replace("${RAGFLOW_USER}", config.user).replace("${RAGFLOW_PASSWORD}", config.password)
        return json.loads(text)
    return {"email": config.user, "password": config.password}


class RagflowClient:
    # 负责与 Ragflow 服务通信（鉴权、检索）
    _session: Optional[requests.Session] = None
    _session_lock = threading.Lock()

    def __init__(self, config: RagflowConfig) -> None:
        self._config = config
        self._token_cache: Optional[str] = None

    @classmethod
    def _get_session(cls) -> requests.Session:
        """Return a process-wide requests.Session with connection pooling.

        Uses HTTPAdapter with configurable pool size to reuse TCP connections
        across requests, avoiding the overhead of new connections per call.
        """
        if cls._session is not None:
            return cls._session
        with cls._session_lock:
            if cls._session is not None:
                return cls._session
            pool_size = int(os.getenv("KB_RAGFLOW_POOL_CONNECTIONS", "10") or "10")
            pool_maxsize = int(os.getenv("KB_RAGFLOW_POOL_MAXSIZE", "20") or "20")
            adapter = requests.adapters.HTTPAdapter(
                pool_connections=max(1, pool_size),
                pool_maxsize=max(1, pool_maxsize),
                pool_block=False,
            )
            session = requests.Session()
            session.mount("http://", adapter)
            session.mount("https://", adapter)
            cls._session = session
            LOGGER.info("ragflow HTTP session created: pool_connections=%d pool_maxsize=%d", pool_size, pool_maxsize)
            return session

    @staticmethod
    def _require_latin1(value: str, *, env_name: str) -> str:
        """
        requests/urllib3 会将 HTTP header value 按 latin-1 编码。
        若环境变量里误填了中文/特殊字符，会在发请求前直接抛 UnicodeEncodeError，
        这里提前转成可读的配置错误，便于定位。
        """
        try:
            value.encode("latin-1")
        except UnicodeEncodeError as exc:  # noqa: PERF203
            raise RuntimeError(
                f"invalid {env_name}: contains non-latin1 characters; please set it to an ASCII token"
            ) from exc
        return value

    def _headers(self, include_cookie: bool = True) -> Dict[str, str]:
        # 统一构建带 token 或 cookie 的请求头
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        
        # 如果使用 Cookie 认证
        if self._config.auth_type == "cookie" and include_cookie and self._config.session_cookie:
            headers["Cookie"] = self._config.session_cookie
        
        # 否则使用 Token 认证
        else:
            token = self._get_token()
            if token:
                prefix = self._config.token_prefix.strip()
                safe_prefix = self._require_latin1(prefix, env_name="RAGFLOW_TOKEN_PREFIX") if prefix else ""
                safe_token = self._require_latin1(str(token), env_name="RAGFLOW_TOKEN")
                value = f"{safe_prefix} {safe_token}".strip() if safe_prefix else safe_token

                header_name = (self._config.token_header or "Authorization").strip()
                # header name 必须是 ASCII
                try:
                    header_name.encode("ascii")
                except UnicodeEncodeError as exc:
                    raise RuntimeError("invalid RAGFLOW_TOKEN_HEADER: must be ASCII") from exc
                headers[header_name] = value
        
        return headers

    def _raise_for_status_with_body(self, resp: requests.Response) -> None:
        try:
            resp.raise_for_status()
        except requests.HTTPError as exc:
            # 尽量把响应体带出来，方便定位反代/鉴权/服务端错误
            body = ""
            try:
                body = truncate(resp.text or "", 800)
            except Exception:
                body = ""
            msg = f"{exc}"
            if body:
                msg = f"{msg} | body={body}"
            raise requests.HTTPError(msg, response=resp) from exc

    @staticmethod
    def _unwrap_and_validate_payload(payload: Any) -> Any:
        """
        Ragflow 部分接口会在 HTTP 200 下返回业务错误：
        {"code":109,"data":false,"message":"Authentication error: API key is invalid!"}
        这里统一把这类错误转成异常，避免后续解析为“空结果”。
        """
        if not isinstance(payload, dict):
            return payload
        if "code" not in payload:
            return payload
        try:
            code = int(payload.get("code"))  # type: ignore[arg-type]
        except Exception:
            code = 0
        message = coerce_str(payload.get("message")) or ""
        data = payload.get("data")

        if code != 0:
            raise RuntimeError(f"ragflow api error: code={code} message={message}")
        # code==0 但 data 为 false/null 且 message 有内容：也视为错误
        if (data is False or data is None) and message:
            raise RuntimeError(f"ragflow api error: message={message}")
        return payload

    def _get_token(self) -> str:
        # token 优先级：显式配置 > 缓存 > 登录获取
        if self._config.token:
            return self._config.token
        if self._token_cache:
            return self._token_cache
        if not (self._config.user and self._config.password):
            return ""
        try:
            token = self._login()
            self._token_cache = token
            return token
        except Exception as exc:  # noqa: BLE001
            LOGGER.warning("RAGFlow login failed: %s", exc)
            return ""

    def _login(self) -> str:
        # 使用账号密码登录获取 token
        url = f"{self._config.base_url}{self._config.auth_path}"
        payload = build_auth_payload(self._config)
        resp = self._get_session().post(
            url,
            json=payload,
            timeout=self._config.timeout_sec,
            verify=self._config.verify_tls,
        )
        resp.raise_for_status()
        data = resp.json()
        token = (
            data.get("token")
            or data.get("access_token")
            or (data.get("data") or {}).get("token")
            or (data.get("data") or {}).get("access_token")
        )
        if not token:
            raise RuntimeError("RAGFlow auth: token not found in response")
        return str(token)

    def search(
        self,
        *,
        dataset_id: str,
        query: str,
        topk: int,
        min_score: float,
        include_quote: bool,
        quote_max_chars: int,
        timeout_sec: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        # 旧检索接口：dataset 级别搜索
        url = f"{self._config.base_url}{self._config.search_url_template.format(dataset_id=dataset_id)}"
        payload = {
            self._config.search_query_key: query,
            self._config.search_topk_key: topk,
            self._config.search_min_score_key: min_score,
            self._config.search_include_content_key: include_quote,
            self._config.search_quote_key: quote_max_chars,
        }
        effective_timeout = (
            timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else self._config.timeout_sec
        )
        resp = self._get_session().post(
            url,
            json=payload,
            headers=self._headers(),
            timeout=effective_timeout,
            verify=self._config.verify_tls,
        )
        self._raise_for_status_with_body(resp)
        payload = self._unwrap_and_validate_payload(resp.json())
        return extract_items(payload)

    def retrieval(
        self,
        *,
        dataset_ids: List[str],
        query: str,
        topk: int,
        min_score: float,
        include_quote: bool,
        quote_max_chars: int,
        timeout_sec: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        # 新检索接口：/api/v1/retrieval（支持 dataset_ids）
        url = f"{self._config.base_url}{self._config.search_url_template}"
        payload = {
            self._config.search_query_key: query,
            self._config.search_dataset_ids_key: dataset_ids,
            self._config.search_page_key: 1,
            self._config.search_page_size_key: max(1, topk),
            self._config.search_topk_key: max(1, topk),
            self._config.search_min_score_key: min_score,
            self._config.search_keyword_key: False,
            self._config.search_highlight_key: include_quote,
        }
        effective_timeout = (
            timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else self._config.timeout_sec
        )
        resp = self._get_session().post(
            url,
            json=payload,
            headers=self._headers(),
            timeout=effective_timeout,
            verify=self._config.verify_tls,
        )
        self._raise_for_status_with_body(resp)
        payload = self._unwrap_and_validate_payload(resp.json())
        return extract_items(payload)


    def retrieval_keyword(
        self,
        *,
        dataset_ids: List[str],
        query: str,
        topk: int,
        min_score: float,
        include_quote: bool,
        quote_max_chars: int,
        timeout_sec: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        # keyword/BM25-like path（取决于 ragflow 版本实现）
        url = f"{self._config.base_url}{self._config.search_url_template}"
        payload = {
            self._config.search_query_key: query,
            self._config.search_dataset_ids_key: dataset_ids,
            self._config.search_page_key: 1,
            self._config.search_page_size_key: max(1, topk),
            self._config.search_topk_key: max(1, topk),
            self._config.search_min_score_key: min_score,
            self._config.search_keyword_key: True,
            self._config.search_highlight_key: include_quote,
        }
        effective_timeout = (
            timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else self._config.timeout_sec
        )
        resp = self._get_session().post(
            url,
            json=payload,
            headers=self._headers(),
            timeout=effective_timeout,
            verify=self._config.verify_tls,
        )
        self._raise_for_status_with_body(resp)
        payload = self._unwrap_and_validate_payload(resp.json())
        return extract_items(payload)

    def get_dataset(self, *, dataset_id: str, timeout_sec: Optional[float] = None) -> Dict[str, Any]:
        """
        获取 dataset 详情。

        注意：部分 Ragflow 部署不支持 GET /api/v1/datasets/{id}（会返回 405/MethodNotAllowed 的业务错误），
        这里改为通过 GET /api/v1/datasets 列表分页查找目标 id，保证兼容性。
        """
        effective_timeout = (
            timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else self._config.timeout_sec
        )

        page_size = int(os.getenv("RAGFLOW_DATASET_PAGE_SIZE", "100") or "100")
        page_size = max(1, min(page_size, 500))
        max_pages = int(os.getenv("RAGFLOW_DATASET_MAX_PAGES", "10") or "10")
        max_pages = max(1, min(max_pages, 100))

        for page in range(1, max_pages + 1):
            url = f"{self._config.base_url}/api/v1/datasets"
            resp = self._get_session().get(
                url,
                params={"page": page, "page_size": page_size},
                headers=self._headers(),
                timeout=effective_timeout,
                verify=self._config.verify_tls,
            )
            self._raise_for_status_with_body(resp)
            payload = self._unwrap_and_validate_payload(resp.json())

            items: List[Dict[str, Any]] = []
            if isinstance(payload, dict):
                raw = payload.get("data")
                if isinstance(raw, list):
                    items = [x for x in raw if isinstance(x, dict)]

            for it in items:
                if coerce_str(it.get("id")) == dataset_id:
                    return it

            # 若返回条数不足一页，提前结束
            if len(items) < page_size:
                break

        raise RuntimeError(f"ragflow dataset not found or not visible: dataset_id={dataset_id}")
    def upload_document(
        self,
        *,
        dataset_id: str,
        file_path: str,
        file_name: str,
        metadata: Optional[Dict[str, str]] = None,
        timeout_sec: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        url = f"{self._config.base_url}/api/v1/datasets/{dataset_id}/documents"
        headers = self._headers()
        headers.pop("Content-Type", None)
        effective_timeout = timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else None
        if effective_timeout is None:
            # 上传通常比检索慢，单独给更长的默认超时，避免走代理时误判超时
            effective_timeout = self._config.upload_timeout_sec if self._config.upload_timeout_sec > 0 else self._config.timeout_sec
        with open(file_path, "rb") as f:
            files = {"file": (file_name, f)}
            data: Dict[str, str] = {}
            if metadata:
                data["metadata"] = json.dumps(metadata, ensure_ascii=False)
            resp = self._get_session().post(
                url,
                files=files,
                data=data or None,
                headers=headers,
                timeout=effective_timeout,
                verify=self._config.verify_tls,
            )
        self._raise_for_status_with_body(resp)
        payload = self._unwrap_and_validate_payload(resp.json())
        items = extract_items(payload)

        # 兼容不同版本/部署的 upload 返回结构：
        # - {"code":0,"data":[{...},{...}]}
        # - {"code":0,"data":{"documents":[...]} }
        # - {"code":0,"data":{"document_id":"...","id":"..."...}}  (单文档对象)
        # - {"document_id":"..."} (极简返回)
        if not items:
            if isinstance(payload, dict):
                raw_data = payload.get("data")
                if isinstance(raw_data, list):
                    items = [x for x in raw_data if isinstance(x, dict)]
                elif isinstance(raw_data, dict):
                    docs = raw_data.get("documents") or raw_data.get("docs")
                    if isinstance(docs, list):
                        items = [x for x in docs if isinstance(x, dict)]
                    else:
                        # 单文档对象：直接包装为 list，供上层提取 document_id/id
                        items = [raw_data]
                else:
                    # 顶层就是一个文档对象
                    items = [payload]
            elif isinstance(payload, list):
                items = [x for x in payload if isinstance(x, dict)]

        return [x for x in items if isinstance(x, dict)]

    def trigger_chunks(
        self,
        *,
        dataset_id: str,
        document_ids: List[str],
        timeout_sec: Optional[float] = None,
    ) -> None:
        url = f"{self._config.base_url}/api/v1/datasets/{dataset_id}/chunks"
        payload = {"document_ids": document_ids}
        effective_timeout = (
            timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else self._config.timeout_sec
        )
        resp = self._get_session().post(
            url,
            json=payload,
            headers=self._headers(),
            timeout=effective_timeout,
            verify=self._config.verify_tls,
        )
        self._raise_for_status_with_body(resp)

    def list_documents(
        self,
        *,
        dataset_id: str,
        document_ids: List[str],
        timeout_sec: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        url = f"{self._config.base_url}/api/v1/datasets/{dataset_id}/documents"
        params = {"ids": ",".join(document_ids)} if document_ids else {}
        effective_timeout = (
            timeout_sec if isinstance(timeout_sec, (int, float)) and timeout_sec > 0 else self._config.timeout_sec
        )
        resp = self._get_session().get(
            url,
            params=params,
            headers=self._headers(),
            timeout=effective_timeout,
            verify=self._config.verify_tls,
        )
        self._raise_for_status_with_body(resp)
        payload = self._unwrap_and_validate_payload(resp.json())
        items = extract_items(payload)
        if not items and isinstance(payload, dict):
            items = (payload.get("data") or {}).get("docs") or (payload.get("data") or {}).get("documents") or []
        return [x for x in items if isinstance(x, dict)]


def _classify_upstream_error(exc: Exception) -> Exception:
    """Wrap raw upstream exceptions into structured KB errors for MCP compatibility."""
    if isinstance(exc, requests.Timeout):
        return KBUpstreamTimeout(f"ragflow upstream timeout: {exc}")
    if isinstance(exc, requests.ConnectionError):
        return KBUpstreamError(f"ragflow connection error: {exc}")
    if isinstance(exc, requests.HTTPError):
        return KBUpstreamError(f"ragflow HTTP error: {exc}")
    return exc


def _observe_upstream(upstream: str, elapsed: float, ok: bool) -> None:
    """Emit Prometheus metrics for upstream calls (lazy import to avoid circular)."""
    try:
        from ..api.http import KB_UPSTREAM_DURATION, KB_UPSTREAM_REQUESTS
        KB_UPSTREAM_REQUESTS.labels(upstream=upstream, status="ok" if ok else "error").inc()
        KB_UPSTREAM_DURATION.labels(upstream=upstream).observe(elapsed)
    except Exception:  # noqa: BLE001
        pass


def search_ragflow(req: SearchRequest) -> Tuple[List[SearchItem], List[str], Dict[str, Any]]:
    from ..core.resilience import get_circuit_breaker, retry_call

    start = time.perf_counter()
    mapping = load_dataset_map(load_config().dataset_map_path)
    config = load_config()
    client = RagflowClient(config)

    cb = get_circuit_breaker("ragflow")
    if cb.is_open:
        raise KBUpstreamError("ragflow circuit breaker is open; upstream unavailable")
    items: List[SearchItem] = []
    errors: List[str] = []
    tasks: List[Tuple[str, dict]] = []
    meta: Dict[str, Any] = {}

    for dataset_id in req.dataset_ids:
        cfg = mapping.get(dataset_id)
        if not cfg:
            errors.append(f"ragflow dataset_id not mapped: {dataset_id}")
            continue
        tasks.append((dataset_id, cfg))

    dataset_timeout = config.dataset_timeout_sec if config.dataset_timeout_sec > 0 else config.timeout_sec
    use_retrieval = "{dataset_id}" not in config.search_url_template

    if use_retrieval:
        ragflow_ids = [cfg["ragflow_dataset_id"] for _, cfg in tasks]
        dataset_lookup = {cfg["ragflow_dataset_id"]: (dataset_id, cfg["kb_namespace"]) for dataset_id, cfg in tasks}
        raw_items: List[Dict[str, Any]] = []
        raw_kw_items: List[Dict[str, Any]] = []
        raw_counts: Dict[str, int] = {}
        raw_kw_counts: Dict[str, int] = {}
        candidate_topk = _recall_candidate_topk(req.topk)
        retrieval_ok = True
        try:
            raw_items = retry_call(
                client.retrieval,
                dataset_ids=ragflow_ids,
                query=req.query,
                topk=candidate_topk,
                min_score=req.min_score,
                include_quote=req.include_quote,
                quote_max_chars=req.quote_max_chars,
                timeout_sec=dataset_timeout,
            )
            hybrid_enabled = (
                (os.getenv("KB_RAGFLOW_HYBRID_ENABLED", "") or "true").strip().lower() in {"1", "true", "yes", "on"}
            )
            p = get_pipeline()
            if p and isinstance(p.ragflow, dict) and p.ragflow.get("hybrid_enabled") is not None:
                hybrid_enabled = bool(p.ragflow.get("hybrid_enabled"))
            if hybrid_enabled:
                try:
                    raw_kw_items = retry_call(
                        client.retrieval_keyword,
                        dataset_ids=ragflow_ids,
                        query=req.query,
                        topk=candidate_topk,
                        min_score=req.min_score,
                        include_quote=req.include_quote,
                        quote_max_chars=req.quote_max_chars,
                        timeout_sec=dataset_timeout,
                    )
                except Exception as exc:  # noqa: BLE001
                    errors.append(f"ragflow keyword retrieval failed: {exc}")

            for raw in raw_items:
                ragflow_dataset_id = coerce_str(raw.get("dataset_id")) or ""
                dataset_id, kb_namespace = dataset_lookup.get(ragflow_dataset_id, ("unknown", "unknown"))
                raw_counts[dataset_id] = raw_counts.get(dataset_id, 0) + 1
                item = map_item(
                    raw,
                    dataset_id=dataset_id,
                    kb_namespace=kb_namespace,
                    include_quote=req.include_quote,
                    quote_max_chars=req.quote_max_chars,
                )
                if isinstance(item.payload, dict):
                    item.payload = dict(item.payload)
                    item.payload["_kb_retrieval_mode"] = "dense"
                if item.score >= req.min_score:
                    items.append(item)

            for raw in raw_kw_items:
                ragflow_dataset_id = coerce_str(raw.get("dataset_id")) or ""
                dataset_id, kb_namespace = dataset_lookup.get(ragflow_dataset_id, ("unknown", "unknown"))
                raw_kw_counts[dataset_id] = raw_kw_counts.get(dataset_id, 0) + 1
                item = map_item(
                    raw,
                    dataset_id=dataset_id,
                    kb_namespace=kb_namespace,
                    include_quote=req.include_quote,
                    quote_max_chars=req.quote_max_chars,
                )
                if isinstance(item.payload, dict):
                    item.payload = dict(item.payload)
                    item.payload["_kb_retrieval_mode"] = "keyword"
                if item.score >= req.min_score:
                    items.append(item)
        except (KBUpstreamError, KBUpstreamTimeout):
            retrieval_ok = False
            cb.record_failure()
            raise
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
            retrieval_ok = False
            cb.record_failure()
            raise _classify_upstream_error(exc) from exc
        except Exception as exc:  # noqa: BLE001
            retrieval_ok = False
            cb.record_failure()
            errors.append(f"ragflow retrieval failed: {exc}")
        else:
            cb.record_success()
        finally:
            _observe_upstream("ragflow", time.perf_counter() - start, retrieval_ok)

        items.sort(key=lambda x: x.score, reverse=True)
        returned_per_dataset: Dict[str, int] = {}
        for item in items:
            returned_per_dataset[item.dataset_id] = returned_per_dataset.get(item.dataset_id, 0) + 1
        meta = {
            "mode": "retrieval",
            "elapsed_ms": int((time.perf_counter() - start) * 1000),
            "dataset_count": {"requested": len(req.dataset_ids), "mapped": len(tasks)},
            "request": {
                "topk": req.topk,
                "candidate_topk": candidate_topk,
                "min_score": req.min_score,
                "include_quote": req.include_quote,
            },
            "counts": {
                "raw": len(raw_items),
                "raw_keyword": len(raw_kw_items),
                "returned": len(items),
                "raw_per_dataset": raw_counts,
                "raw_keyword_per_dataset": raw_kw_counts,
                "returned_per_dataset": returned_per_dataset,
            },
            "scores": _score_stats(items),
        }
        return items[: req.topk], errors, meta

    # 旧接口：分 dataset 并发调用
    max_workers = max(1, min(len(tasks) if tasks else 1, max(1, config.max_concurrency)))

    def _search_one(dataset_id: str, cfg: dict) -> Tuple[str, int, List[SearchItem], int]:
        sub_start = time.perf_counter()
        ragflow_dataset_id = cfg["ragflow_dataset_id"]
        kb_namespace = cfg["kb_namespace"]
        candidate_topk = _recall_candidate_topk(req.topk)
        try:
            raw_items = retry_call(
                client.search,
                dataset_id=ragflow_dataset_id,
                query=req.query,
                topk=candidate_topk,
                min_score=req.min_score,
                include_quote=req.include_quote,
                quote_max_chars=req.quote_max_chars,
                timeout_sec=dataset_timeout,
            )
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
            raise _classify_upstream_error(exc) from exc
        raw_count = len(raw_items)
        mapped: List[SearchItem] = []
        for raw in raw_items:
            item = map_item(
                raw,
                dataset_id=dataset_id,
                kb_namespace=kb_namespace,
                include_quote=req.include_quote,
                quote_max_chars=req.quote_max_chars,
            )
            if item.score >= req.min_score:
                mapped.append(item)
        elapsed_ms = int((time.perf_counter() - sub_start) * 1000)
        return dataset_id, raw_count, mapped, elapsed_ms

    per_dataset: Dict[str, Dict[str, Any]] = {}
    search_ok = True
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_map = {executor.submit(_search_one, dataset_id, cfg): dataset_id for dataset_id, cfg in tasks}
        for future in as_completed(future_map):
            dataset_id = future_map[future]
            try:
                dataset_id, raw_count, mapped, elapsed_ms = future.result()
                per_dataset[dataset_id] = {
                    "raw_count": raw_count,
                    "returned_count": len(mapped),
                    "elapsed_ms": elapsed_ms,
                    "candidate_topk": _recall_candidate_topk(req.topk),
                }
                items.extend(mapped)
            except (KBUpstreamError, KBUpstreamTimeout):
                search_ok = False
                cb.record_failure()
                raise
            except Exception as exc:  # noqa: BLE001
                search_ok = False
                cb.record_failure()
                errors.append(f"ragflow search failed: dataset_id={dataset_id} err={exc}")

    if search_ok:
        cb.record_success()
    _observe_upstream("ragflow", time.perf_counter() - start, search_ok)
    items.sort(key=lambda x: x.score, reverse=True)
    items = items[: req.topk]
    meta = {
        "mode": "dataset_search",
        "elapsed_ms": int((time.perf_counter() - start) * 1000),
        "dataset_count": {"requested": len(req.dataset_ids), "mapped": len(tasks)},
        "request": {"topk": req.topk, "min_score": req.min_score, "include_quote": req.include_quote},
        "counts": {
            "raw": sum(value["raw_count"] for value in per_dataset.values()),
            "returned": len(items),
            "per_dataset": per_dataset,
        },
        "scores": _score_stats(items),
    }
    return items, errors, meta
