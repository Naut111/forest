from __future__ import annotations

"""Query rewriting / expansion / decomposition for improved recall.

Supports multiple strategies (composable):
- keyword_expand: Add synonyms and related terms for CJK and English
- sub_query: Decompose complex multi-part questions into atomic queries
- hyde: Generate Hypothetical Document Embedding (requires LLM)
- llm: Use LLM to rewrite/rephrase query (requires LLM)

Environment variables:
- KB_QUERY_REWRITE_ENABLED: true/false (default: true)
- KB_QUERY_REWRITE_STRATEGIES: comma-separated list (default: keyword_expand)
- KB_QUERY_REWRITE_LLM_URL: LLM endpoint for hyde/llm strategies
- KB_QUERY_REWRITE_LLM_MODEL: model name
- KB_QUERY_REWRITE_LLM_TIMEOUT_SEC: timeout (default: 5)
- KB_QUERY_REWRITE_MAX_EXPANSIONS: max expansion terms (default: 5)
"""

import logging
import os
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.query_rewriter")


@dataclass
class RewriteResult:
    """Result of query rewriting."""
    original_query: str
    rewritten_query: str
    sub_queries: List[str] = field(default_factory=list)
    expansions: List[str] = field(default_factory=list)
    strategy_applied: List[str] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RewriteConfig:
    enabled: bool
    strategies: List[str]
    llm_url: str
    llm_model: str
    llm_timeout_sec: float
    max_expansions: int


def load_rewrite_config() -> RewriteConfig:
    enabled = (os.getenv("KB_QUERY_REWRITE_ENABLED", "true") or "true").strip().lower() in {
        "1", "true", "yes", "on",
    }
    strategies_raw = (os.getenv("KB_QUERY_REWRITE_STRATEGIES", "keyword_expand") or "keyword_expand").strip()
    strategies = [s.strip() for s in strategies_raw.split(",") if s.strip()]
    llm_url = (os.getenv("KB_QUERY_REWRITE_LLM_URL", "") or "").strip()
    llm_model = (os.getenv("KB_QUERY_REWRITE_LLM_MODEL", "") or "").strip()
    llm_timeout_sec = float(os.getenv("KB_QUERY_REWRITE_LLM_TIMEOUT_SEC", "5") or "5")
    max_expansions = int(os.getenv("KB_QUERY_REWRITE_MAX_EXPANSIONS", "5") or "5")

    try:
        from .pipeline_context import get_pipeline
        p = get_pipeline()
        if p and hasattr(p, "query_rewrite") and isinstance(p.query_rewrite, dict):
            cfg = p.query_rewrite
            if cfg.get("enabled") is not None:
                enabled = bool(cfg["enabled"])
            if cfg.get("strategies"):
                strategies = [s.strip() for s in str(cfg["strategies"]).split(",") if s.strip()]
    except Exception:
        pass

    return RewriteConfig(
        enabled=enabled,
        strategies=strategies,
        llm_url=llm_url,
        llm_model=llm_model,
        llm_timeout_sec=llm_timeout_sec,
        max_expansions=max_expansions,
    )


# ---------------------------------------------------------------------------
# Strategy interface
# ---------------------------------------------------------------------------

class RewriteStrategy(ABC):
    @abstractmethod
    def rewrite(self, query: str, config: RewriteConfig) -> RewriteResult:
        ...


# ---------------------------------------------------------------------------
# Keyword expansion (no external dependency)
# ---------------------------------------------------------------------------

_SYNONYM_MAP: Dict[str, List[str]] = {
    # governance / policy
    "政策": ["制度", "办法", "规定", "措施"],
    "制度": ["政策", "规定", "办法"],
    "办法": ["制度", "措施", "规定"],
    "规定": ["政策", "制度", "办法"],
    "意见": ["建议", "指导意见"],
    "通知": ["公告", "文件"],
    "规划": ["计划", "方案"],
    # tech
    "数字经济": ["数字化", "数字产业"],
    "数据": ["信息", "数据资源"],
    "安全": ["保障", "防护"],
    "标准": ["规范", "准则"],
    "平台": ["系统", "服务"],
    # common query patterns
    "什么是": ["定义", "含义", "概念"],
    "如何": ["怎么", "怎样", "方法"],
    "哪些": ["包括", "包含", "列举"],
    "区别": ["差异", "不同", "对比"],
    "优势": ["优点", "好处", "亮点"],
    # English
    "policy": ["regulation", "rule", "guideline"],
    "data": ["information", "dataset"],
    "security": ["protection", "safety"],
    "standard": ["specification", "guideline"],
}


class KeywordExpandStrategy(RewriteStrategy):
    """Expand query with synonyms and related terms."""

    def rewrite(self, query: str, config: RewriteConfig) -> RewriteResult:
        expansions: List[str] = []
        for term, synonyms in _SYNONYM_MAP.items():
            if term in query:
                for syn in synonyms[:config.max_expansions]:
                    if syn not in query and syn not in expansions:
                        expansions.append(syn)
                        if len(expansions) >= config.max_expansions:
                            break
            if len(expansions) >= config.max_expansions:
                break

        if not expansions:
            return RewriteResult(
                original_query=query,
                rewritten_query=query,
                strategy_applied=["keyword_expand"],
                meta={"expansions_count": 0},
            )

        expanded_query = query + " " + " ".join(expansions)
        return RewriteResult(
            original_query=query,
            rewritten_query=expanded_query,
            expansions=expansions,
            strategy_applied=["keyword_expand"],
            meta={"expansions_count": len(expansions)},
        )


# ---------------------------------------------------------------------------
# Sub-query decomposition (rule-based)
# ---------------------------------------------------------------------------

_CONJUNCTION_PATTERNS = [
    re.compile(r"(.+?)(?:以及|和|与|还有|并且|同时)(.+)", re.DOTALL),
    re.compile(r"(.+?)(?:，|,)\s*(?:另外|此外|还)(.+)", re.DOTALL),
]

_MULTI_QUESTION_PATTERN = re.compile(
    r"(.+?[？?])\s*(.+?[？?])", re.DOTALL,
)


class SubQueryStrategy(RewriteStrategy):
    """Decompose compound questions into atomic sub-queries."""

    def rewrite(self, query: str, config: RewriteConfig) -> RewriteResult:
        sub_queries: List[str] = []

        multi = _MULTI_QUESTION_PATTERN.match(query)
        if multi:
            for g in multi.groups():
                q = g.strip()
                if q and len(q) >= 4:
                    sub_queries.append(q)

        if not sub_queries:
            for pattern in _CONJUNCTION_PATTERNS:
                m = pattern.match(query)
                if m:
                    for g in m.groups():
                        q = g.strip()
                        if q and len(q) >= 4:
                            sub_queries.append(q)
                    break

        if len(sub_queries) <= 1:
            return RewriteResult(
                original_query=query,
                rewritten_query=query,
                strategy_applied=["sub_query"],
                meta={"decomposed": False},
            )

        return RewriteResult(
            original_query=query,
            rewritten_query=query,
            sub_queries=sub_queries[:5],
            strategy_applied=["sub_query"],
            meta={"decomposed": True, "sub_count": len(sub_queries)},
        )


# ---------------------------------------------------------------------------
# LLM-based rewriting (HyDE / paraphrase)
# ---------------------------------------------------------------------------

_REWRITE_PROMPT = """请将以下用户查询改写为更适合知识库检索的形式。
要求：
1. 保留核心语义，补充关键词
2. 去掉口语化表达
3. 如果查询含指代词（"它"、"那个"），请尝试还原指代对象
4. 直接输出改写后的查询，不要解释

用户查询：{query}

改写后的查询："""

_HYDE_PROMPT = """请根据以下问题，写一段可能包含答案的简短文档段落（100字以内）。
不需要真实准确，只需要用相关的专业术语和关键词描述可能的答案。

问题：{query}

文档段落："""


class LLMRewriteStrategy(RewriteStrategy):
    """Use LLM to rewrite the query for better retrieval."""

    def __init__(self, mode: str = "rewrite") -> None:
        self._mode = mode

    def rewrite(self, query: str, config: RewriteConfig) -> RewriteResult:
        if not config.llm_url:
            return RewriteResult(
                original_query=query,
                rewritten_query=query,
                strategy_applied=[self._mode],
                meta={"skipped": True, "reason": "no llm_url"},
            )

        prompt = _REWRITE_PROMPT.format(query=query) if self._mode == "rewrite" else _HYDE_PROMPT.format(query=query)

        try:
            from .llm_client import call_llm_chat
            rewritten = call_llm_chat(
                url=config.llm_url,
                model=config.llm_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.3,
                timeout_sec=config.llm_timeout_sec,
                api_key_env="KB_QUERY_REWRITE_LLM_API_KEY",
            ) or ""

            if not rewritten or len(rewritten) < 3:
                return RewriteResult(
                    original_query=query,
                    rewritten_query=query,
                    strategy_applied=[self._mode],
                    meta={"skipped": True, "reason": "empty llm response"},
                )

            if self._mode == "hyde":
                combined = f"{query} {rewritten}"
                return RewriteResult(
                    original_query=query,
                    rewritten_query=combined,
                    strategy_applied=["hyde"],
                    meta={"hyde_doc": rewritten},
                )

            return RewriteResult(
                original_query=query,
                rewritten_query=rewritten,
                strategy_applied=["llm_rewrite"],
                meta={"llm_rewritten": rewritten},
            )

        except Exception as exc:
            LOGGER.warning("LLM rewrite failed, using original query: %s", exc)
            return RewriteResult(
                original_query=query,
                rewritten_query=query,
                strategy_applied=[self._mode],
                meta={"skipped": True, "reason": str(exc)},
            )


# ---------------------------------------------------------------------------
# Strategy registry & orchestrator
# ---------------------------------------------------------------------------

_STRATEGY_REGISTRY: Dict[str, RewriteStrategy] = {
    "keyword_expand": KeywordExpandStrategy(),
    "sub_query": SubQueryStrategy(),
}


def register_rewrite_strategy(name: str, strategy: RewriteStrategy) -> None:
    _STRATEGY_REGISTRY[name] = strategy


def rewrite_query(query: str, config: Optional[RewriteConfig] = None) -> RewriteResult:
    """Apply configured rewrite strategies to a query.

    Strategies are applied sequentially — each one builds on the previous result.
    """
    if config is None:
        config = load_rewrite_config()

    if not config.enabled:
        return RewriteResult(original_query=query, rewritten_query=query, meta={"enabled": False})

    current_query = query
    all_sub_queries: List[str] = []
    all_expansions: List[str] = []
    all_strategies: List[str] = []
    all_meta: Dict[str, Any] = {}

    for strategy_name in config.strategies:
        strategy: Optional[RewriteStrategy] = _STRATEGY_REGISTRY.get(strategy_name)

        if strategy is None:
            if strategy_name in ("llm", "rewrite", "llm_rewrite"):
                strategy = LLMRewriteStrategy(mode="rewrite")
            elif strategy_name == "hyde":
                strategy = LLMRewriteStrategy(mode="hyde")
            else:
                LOGGER.debug("unknown rewrite strategy: %s", strategy_name)
                continue

        result = strategy.rewrite(current_query, config)
        current_query = result.rewritten_query
        all_sub_queries.extend(result.sub_queries)
        all_expansions.extend(result.expansions)
        all_strategies.extend(result.strategy_applied)
        all_meta[strategy_name] = result.meta

    return RewriteResult(
        original_query=query,
        rewritten_query=current_query,
        sub_queries=all_sub_queries,
        expansions=all_expansions,
        strategy_applied=all_strategies,
        meta=all_meta,
    )
