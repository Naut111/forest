from __future__ import annotations

"""可插拔重排层（企业级）。

支持模式：
- off: 不重排
- lexical: 基于 token 重叠 + 短语匹配的轻量重排（默认 baseline）
- model: 基于外部模型服务的语义重排（支持 BGE/Cohere/Jina/DashScope/通用格式）

通过 pipeline context 或环境变量控制，新模式只需实现 RerankPlugin 接口。

Environment variables (when mode=model):
- KB_RERANK_MODEL_URL: rerank API endpoint
- KB_RERANK_MODEL_NAME: model name (e.g. BAAI/bge-reranker-v2-m3)
- KB_RERANK_MODEL_FORMAT: api format — auto|tei|cohere|jina|dashscope|openai (default: auto)
- KB_RERANK_MODEL_API_KEY: API key for cloud services (Cohere/Jina/DashScope)
- KB_RERANK_MODEL_TIMEOUT_SEC: timeout (default: 5)
"""

import logging
import os
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from .models import SearchItem, SearchRequest
from .pipeline_context import get_pipeline

LOGGER = logging.getLogger("kb.rerank")


@dataclass(frozen=True)
class RerankConfig:
    mode: str  # off|lexical|model
    alpha: float  # final = alpha*orig + (1-alpha)*rerank
    max_items: int
    model_url: str
    model_name: str
    model_timeout_sec: float
    model_format: str  # auto|tei|cohere|jina|openai
    model_api_key: str


def load_rerank_config() -> RerankConfig:
    mode = (os.getenv("KB_RERANK_MODE", "lexical") or "lexical").strip().lower()
    if mode not in {"off", "lexical", "model"}:
        mode = "lexical"
    alpha = float(os.getenv("KB_RERANK_ALPHA", "0.7") or "0.7")
    alpha = max(0.0, min(alpha, 1.0))
    max_items = int(os.getenv("KB_RERANK_MAX_ITEMS", "50") or "50")
    max_items = max(1, min(max_items, 500))
    model_url = (os.getenv("KB_RERANK_MODEL_URL", "") or "").strip()
    model_name = (os.getenv("KB_RERANK_MODEL_NAME", "") or "").strip()
    model_timeout_sec = float(os.getenv("KB_RERANK_MODEL_TIMEOUT_SEC", "5") or "5")
    model_format = (os.getenv("KB_RERANK_MODEL_FORMAT", "auto") or "auto").strip().lower()
    model_api_key = (os.getenv("KB_RERANK_MODEL_API_KEY", "") or "").strip()

    p = get_pipeline()
    if p and isinstance(p.rerank, dict):
        cfg = p.rerank
        raw_mode = str(cfg.get("mode") or "").strip().lower()
        if raw_mode in {"off", "lexical", "model"}:
            mode = raw_mode
        if cfg.get("alpha") is not None:
            try:
                alpha = float(cfg.get("alpha"))
            except Exception:
                pass
            alpha = max(0.0, min(alpha, 1.0))
        if cfg.get("max_items") is not None:
            try:
                max_items = int(float(cfg.get("max_items")))
            except Exception:
                pass
            max_items = max(1, min(max_items, 500))
        if cfg.get("model_url"):
            model_url = str(cfg["model_url"]).strip()
        if cfg.get("model_name"):
            model_name = str(cfg["model_name"]).strip()
        if cfg.get("model_format"):
            model_format = str(cfg["model_format"]).strip().lower()

    return RerankConfig(
        mode=mode, alpha=alpha, max_items=max_items,
        model_url=model_url, model_name=model_name, model_timeout_sec=model_timeout_sec,
        model_format=model_format, model_api_key=model_api_key,
    )


# ---- 插件接口 ----

class RerankPlugin(ABC):
    """重排插件接口。实现此接口即可接入新的 rerank 策略。"""

    @abstractmethod
    def score(self, query: str, items: List[SearchItem]) -> List[float]:
        """返回与 items 等长的 rerank 分数列表（0~1）。"""
        ...


# ---- Lexical 重排 ----

_word_re = re.compile(r"[0-9A-Za-z_]+", re.UNICODE)


def _is_cjk(ch: str) -> bool:
    code = ord(ch)
    return (
        0x4E00 <= code <= 0x9FFF
        or 0x3400 <= code <= 0x4DBF
        or 0x20000 <= code <= 0x2A6DF
        or 0x2A700 <= code <= 0x2B73F
        or 0x2B740 <= code <= 0x2B81F
        or 0x2B820 <= code <= 0x2CEAF
    )


def _tokens(text: str) -> List[str]:
    if not text:
        return []
    text = text.lower()
    out: List[str] = []
    out.extend(_word_re.findall(text))
    for ch in text:
        if _is_cjk(ch):
            out.append(ch)
    return out


def _overlap_score(query: str, doc: str) -> float:
    q = _tokens(query)
    d = _tokens(doc)
    if not q or not d:
        return 0.0
    qset = set(q)
    dset = set(d)
    inter = qset.intersection(dset)
    return float(len(inter) / max(1, len(qset)))


def _phrase_bonus(query: str, doc: str) -> float:
    q = " ".join((query or "").lower().split())
    d = " ".join((doc or "").lower().split())
    if not q or not d:
        return 0.0
    return 0.2 if q in d else 0.0


class LexicalPlugin(RerankPlugin):
    def score(self, query: str, items: List[SearchItem]) -> List[float]:
        scores: List[float] = []
        for item in items:
            text_parts = []
            if item.title:
                text_parts.append(item.title)
            if item.quote:
                text_parts.append(item.quote)
            if item.uri:
                text_parts.append(item.uri)
            doc_text = "\n".join(text_parts)
            rr = _overlap_score(query, doc_text)
            bonus = _phrase_bonus(query, doc_text)
            scores.append(rr + bonus)
        return scores


# ---- Model-based 重排（支持 BGE/Cohere/Jina/TEI/OpenAI 多格式） ----


def _build_documents(items: List[SearchItem]) -> List[str]:
    """Extract text representation from search items for reranking."""
    documents = []
    for item in items:
        parts = []
        if item.title:
            parts.append(item.title)
        if item.quote:
            parts.append(item.quote)
        documents.append("\n".join(parts) or item.doc_id)
    return documents


def _detect_format(url: str) -> str:
    """Auto-detect API format from URL."""
    lower = url.lower()
    if "dashscope" in lower or "aliyuncs.com" in lower:
        return "dashscope"
    if "cohere" in lower or "api.cohere.ai" in lower:
        return "cohere"
    if "jina" in lower or "api.jina.ai" in lower:
        return "jina"
    if "/rerank" in lower and ("tei" in lower or "huggingface" in lower or "localhost" in lower or "127.0.0.1" in lower):
        return "tei"
    return "openai"


class ModelPlugin(RerankPlugin):
    """Multi-format cross-encoder reranker.

    Supports:
    - tei: HuggingFace Text Embeddings Inference (BGE-reranker, etc.)
    - cohere: Cohere Rerank API
    - jina: Jina Reranker API
    - dashscope: 阿里云百炼 gte-rerank / qwen3-rerank API
    - openai: Generic OpenAI-compatible format (default fallback)
    """

    def __init__(self, url: str, model_name: str, timeout_sec: float,
                 api_format: str = "auto", api_key: str = "") -> None:
        self._url = url
        self._model_name = model_name
        self._timeout_sec = timeout_sec
        self._api_key = api_key
        self._format = api_format if api_format != "auto" else _detect_format(url)

    def _headers(self) -> Dict[str, str]:
        h: Dict[str, str] = {"Content-Type": "application/json"}
        if self._api_key:
            if self._format == "cohere":
                h["Authorization"] = f"Bearer {self._api_key}"
            elif self._format == "jina":
                h["Authorization"] = f"Bearer {self._api_key}"
            else:
                h["Authorization"] = f"Bearer {self._api_key}"
        return h

    def score(self, query: str, items: List[SearchItem]) -> List[float]:
        if not self._url:
            LOGGER.warning("model rerank: model_url not configured, falling back to zero scores")
            return [0.0] * len(items)

        documents = _build_documents(items)

        try:
            if self._format == "tei":
                return self._score_tei(query, documents, len(items))
            elif self._format == "cohere":
                return self._score_cohere(query, documents, len(items))
            elif self._format == "jina":
                return self._score_jina(query, documents, len(items))
            elif self._format == "dashscope":
                return self._score_dashscope(query, documents, len(items))
            else:
                return self._score_generic(query, documents, len(items))
        except Exception as exc:
            LOGGER.warning("model rerank failed (%s), falling back to lexical: %s", self._format, exc)
            fallback = LexicalPlugin()
            return fallback.score(query, items)

    def _score_tei(self, query: str, documents: List[str], n: int) -> List[float]:
        """HuggingFace TEI / BGE-reranker format.
        POST /rerank  {"query": "...", "texts": [...]}
        Response: [{"index": 0, "score": 0.95}, ...]
        """
        import requests
        payload: Dict[str, Any] = {"query": query, "texts": documents}
        if self._model_name:
            payload["model"] = self._model_name
        resp = requests.post(
            self._url.rstrip("/") + "/rerank",
            json=payload, headers=self._headers(), timeout=self._timeout_sec,
        )
        resp.raise_for_status()
        results = resp.json()
        if isinstance(results, list):
            return self._parse_index_score(results, n)
        return self._parse_index_score(results.get("results", results.get("data", [])), n)

    def _score_cohere(self, query: str, documents: List[str], n: int) -> List[float]:
        """Cohere Rerank API.
        POST /v2/rerank  {"query": "...", "documents": [...], "model": "...", "top_n": ...}
        Response: {"results": [{"index": 0, "relevance_score": 0.95}, ...]}
        """
        import requests
        url = self._url.rstrip("/")
        if "/rerank" not in url:
            url += "/v2/rerank"
        payload: Dict[str, Any] = {
            "query": query,
            "documents": documents,
            "top_n": n,
        }
        if self._model_name:
            payload["model"] = self._model_name
        resp = requests.post(url, json=payload, headers=self._headers(), timeout=self._timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        return self._parse_index_score(data.get("results", []), n, score_key="relevance_score")

    def _score_jina(self, query: str, documents: List[str], n: int) -> List[float]:
        """Jina Reranker API.
        POST /v1/rerank  {"query": "...", "documents": [...], "model": "...", "top_n": ...}
        Response: {"results": [{"index": 0, "relevance_score": 0.95}, ...]}
        """
        import requests
        url = self._url.rstrip("/")
        if "/rerank" not in url:
            url += "/v1/rerank"
        payload: Dict[str, Any] = {
            "query": query,
            "documents": documents,
            "top_n": n,
        }
        if self._model_name:
            payload["model"] = self._model_name
        resp = requests.post(url, json=payload, headers=self._headers(), timeout=self._timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        return self._parse_index_score(data.get("results", []), n, score_key="relevance_score")

    def _score_dashscope(self, query: str, documents: List[str], n: int) -> List[float]:
        """阿里云百炼 DashScope Rerank API (gte-rerank-v2 / qwen3-rerank).
        POST https://dashscope.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank
        {"model": "gte-rerank-v2", "input": {"query": "...", "documents": [...]}}
        Response: {"output": {"results": [{"index": 0, "relevance_score": 0.95}, ...]}}
        """
        import requests
        url = self._url.rstrip("/")
        if "/text-rerank" not in url:
            url += "/api/v1/services/rerank/text-rerank/text-rerank"
        payload: Dict[str, Any] = {
            "model": self._model_name or "gte-rerank-v2",
            "input": {
                "query": query,
                "documents": documents,
            },
        }
        resp = requests.post(url, json=payload, headers=self._headers(), timeout=self._timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("output", {}).get("results", [])
        return self._parse_index_score(results, n, score_key="relevance_score")

    def _score_generic(self, query: str, documents: List[str], n: int) -> List[float]:
        """Generic rerank format (OpenAI-compatible).
        POST /rerank  {"query": "...", "documents": [...], "model": "..."}
        Response: {"results": [{"index": 0, "relevance_score": 0.95}, ...]}
        """
        import requests
        payload: Dict[str, Any] = {"query": query, "documents": documents}
        if self._model_name:
            payload["model"] = self._model_name
        resp = requests.post(self._url, json=payload, headers=self._headers(), timeout=self._timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", data.get("data", []))
        if isinstance(results, list):
            return self._parse_index_score(results, n)
        return [0.0] * n

    @staticmethod
    def _parse_index_score(results: List[Any], n: int, score_key: str = "score") -> List[float]:
        """Parse [{index: int, score/relevance_score: float}, ...] into ordered score list."""
        score_map: Dict[int, float] = {}
        for r in results:
            if not isinstance(r, dict):
                continue
            idx = int(r.get("index", -1))
            sc = float(r.get(score_key, r.get("score", r.get("relevance_score", 0))))
            if 0 <= idx < n:
                score_map[idx] = sc
        return [score_map.get(i, 0.0) for i in range(n)]


# ---- 插件注册 ----

_PLUGINS: Dict[str, Callable[[], RerankPlugin]] = {
    "lexical": lambda: LexicalPlugin(),
}


def register_rerank_plugin(name: str, factory: Callable[[], RerankPlugin]) -> None:
    """注册自定义重排插件。"""
    _PLUGINS[name] = factory


def _get_plugin(cfg: RerankConfig) -> Optional[RerankPlugin]:
    if cfg.mode == "model":
        return ModelPlugin(
            url=cfg.model_url,
            model_name=cfg.model_name,
            timeout_sec=cfg.model_timeout_sec,
            api_format=cfg.model_format,
            api_key=cfg.model_api_key,
        )
    factory = _PLUGINS.get(cfg.mode)
    if factory:
        return factory()
    return None


# ---- 主入口 ----

def rerank_items(req: SearchRequest, items: List[SearchItem]) -> Tuple[List[SearchItem], Dict[str, object]]:
    cfg = load_rerank_config()
    if cfg.mode == "off" or not items:
        return items, {"mode": "off", "applied": False}

    plugin = _get_plugin(cfg)
    if plugin is None:
        return items, {"mode": cfg.mode, "applied": False, "reason": "plugin_not_found"}

    head = items[: cfg.max_items]
    tail = items[cfg.max_items :]

    rerank_scores = plugin.score(req.query, head)

    scored: List[Tuple[float, SearchItem]] = []
    for idx, item in enumerate(head):
        orig = float(item.score)
        rr = rerank_scores[idx] if idx < len(rerank_scores) else 0.0
        final = cfg.alpha * orig + (1.0 - cfg.alpha) * rr
        payload = item.payload if isinstance(item.payload, dict) else {}
        payload = dict(payload)
        payload["_kb_rerank"] = {
            "mode": cfg.mode,
            "orig_score": round(orig, 6),
            "rerank_score": round(float(rr), 6),
            "alpha": cfg.alpha,
            "final": round(float(final), 6),
        }
        item.payload = payload
        item.score = round(float(final), 6)
        scored.append((item.score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    reranked = [it for _, it in scored] + tail
    return reranked, {"mode": cfg.mode, "applied": True, "alpha": cfg.alpha, "reranked_items": len(head)}

