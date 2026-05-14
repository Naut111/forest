from __future__ import annotations

"""Conversation-aware query contextualization.

Resolves coreferences and enriches the search query with conversation context
so that follow-up questions like "它的安全标准是什么?" or "上面提到的那个政策"
retrieve correctly even without the explicit subject.

Strategies:
- rule_based: Fast, no external dependency — handles common CJK/EN patterns
- llm: Use LLM to produce a standalone contextualized query (highest quality)

Environment variables:
- KB_CONVERSATION_ENABLED: true/false (default: true)
- KB_CONVERSATION_STRATEGY: rule_based|llm (default: rule_based)
- KB_CONVERSATION_MAX_TURNS: max history turns to consider (default: 5)
- KB_CONVERSATION_LLM_URL: LLM endpoint (same format as query rewriter)
- KB_CONVERSATION_LLM_MODEL: model name
"""

import logging
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .models import ConversationTurn

LOGGER = logging.getLogger("kb.conversation")


@dataclass
class ContextResult:
    original_query: str
    contextualized_query: str
    strategy: str
    context_used: bool
    meta: Dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# CJK / EN coreference patterns
# ---------------------------------------------------------------------------

_COREFERENCE_PATTERNS_ZH = [
    re.compile(r"^(它|这个|那个|该|上述|前述|上面|之前)"),
    re.compile(r"(它的|这个的|那个的|该|上述的|前面提到的)"),
    re.compile(r"(这些|那些|上面的|之前的)"),
    re.compile(r"(还有呢|继续|接着说|详细说说|展开讲讲)"),
]

_COREFERENCE_PATTERNS_EN = [
    re.compile(r"\b(it|its|this|that|these|those|the above|mentioned)\b", re.IGNORECASE),
    re.compile(r"\b(tell me more|go on|continue|elaborate)\b", re.IGNORECASE),
]


def _has_coreference(query: str) -> bool:
    """Check if the query contains coreference or follow-up patterns."""
    for p in _COREFERENCE_PATTERNS_ZH:
        if p.search(query):
            return True
    for p in _COREFERENCE_PATTERNS_EN:
        if p.search(query):
            return True
    return len(query.strip()) < 8


def _extract_key_entities(text: str) -> List[str]:
    """Extract likely key entities/nouns from text (simple heuristic)."""
    entities: List[str] = []

    # CJK: quoted terms, 《book titles》
    for m in re.finditer(r"[\u300a\u300e\u201c\u2018](.+?)[\u300b\u300f\u201d\u2019]", text):
        entities.append(m.group(1))

    # CJK: long noun phrases (4+ char sequences without common stopwords)
    cjk_phrases = re.findall(r"[\u4e00-\u9fff]{4,}", text)
    stopwords = {"但是", "因为", "所以", "如果", "虽然", "不过", "而且", "然后", "可以", "需要", "已经", "正在"}
    for phrase in cjk_phrases:
        if phrase not in stopwords and phrase not in entities:
            entities.append(phrase)

    # English: capitalized phrases
    for m in re.finditer(r"\b([A-Z][a-z]+(?: [A-Z][a-z]+)+)\b", text):
        entities.append(m.group(1))

    return entities[:10]


# ---------------------------------------------------------------------------
# Rule-based contextualization
# ---------------------------------------------------------------------------

def _contextualize_rule_based(
    query: str,
    history: List[ConversationTurn],
    max_turns: int,
) -> ContextResult:
    """Fast rule-based context fusion."""
    if not history:
        return ContextResult(
            original_query=query,
            contextualized_query=query,
            strategy="rule_based",
            context_used=False,
        )

    recent = history[-max_turns:]
    has_coref = _has_coreference(query)

    if not has_coref:
        return ContextResult(
            original_query=query,
            contextualized_query=query,
            strategy="rule_based",
            context_used=False,
            meta={"reason": "no coreference detected"},
        )

    # Collect entities from recent turns
    context_entities: List[str] = []
    for turn in reversed(recent):
        ents = _extract_key_entities(turn.content)
        for e in ents:
            if e not in context_entities:
                context_entities.append(e)
        if len(context_entities) >= 5:
            break

    if not context_entities:
        last_user_msgs = [t.content for t in recent if t.role == "user"]
        if last_user_msgs:
            context_entities = [last_user_msgs[-1][:50]]

    # Build contextualized query
    context_prefix = "、".join(context_entities[:3])
    contextualized = f"关于{context_prefix}，{query}" if context_entities else query

    return ContextResult(
        original_query=query,
        contextualized_query=contextualized,
        strategy="rule_based",
        context_used=True,
        meta={
            "entities": context_entities[:5],
            "turns_used": len(recent),
        },
    )


# ---------------------------------------------------------------------------
# LLM-based contextualization
# ---------------------------------------------------------------------------

_CONTEXT_PROMPT = """你是一个查询改写助手。用户在多轮对话中提问，当前查询可能包含指代词或省略了主语。
请根据对话历史，将当前查询改写为一个独立的、不需要上下文就能理解的完整问题。

对话历史：
{history}

当前查询：{query}

要求：
1. 保留用户的原始意图
2. 将指代词替换为具体名词
3. 如果查询已经是完整的，直接返回原文
4. 只输出改写后的查询，不要解释

改写后的查询："""


def _contextualize_llm(
    query: str,
    history: List[ConversationTurn],
    max_turns: int,
) -> ContextResult:
    """Use LLM to produce a standalone contextualized query."""
    llm_url = (os.getenv("KB_CONVERSATION_LLM_URL", "") or "").strip()
    llm_model = (os.getenv("KB_CONVERSATION_LLM_MODEL", "") or "").strip()

    if not llm_url:
        return _contextualize_rule_based(query, history, max_turns)

    recent = history[-max_turns:]
    history_text = "\n".join(f"{'用户' if t.role == 'user' else '助手'}: {t.content[:200]}" for t in recent)
    prompt = _CONTEXT_PROMPT.format(history=history_text, query=query)

    try:
        from .llm_client import call_llm_chat
        rewritten = call_llm_chat(
            url=llm_url,
            model=llm_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.1,
            timeout_sec=float(os.getenv("KB_CONVERSATION_LLM_TIMEOUT_SEC", "5") or "5"),
            api_key_env="KB_CONVERSATION_LLM_API_KEY",
        ) or ""

        if rewritten and len(rewritten) >= 3 and rewritten != query:
            return ContextResult(
                original_query=query,
                contextualized_query=rewritten,
                strategy="llm",
                context_used=True,
                meta={"llm_contextualized": rewritten, "turns_used": len(recent)},
            )
    except Exception as exc:
        LOGGER.warning("LLM contextualization failed, falling back to rule_based: %s", exc)

    return _contextualize_rule_based(query, history, max_turns)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def contextualize_query(
    query: str,
    history: Optional[List[ConversationTurn]],
) -> ContextResult:
    """Contextualize a query using conversation history.

    Returns the original query unchanged if no context is needed.
    """
    enabled = (os.getenv("KB_CONVERSATION_ENABLED", "true") or "true").strip().lower() in {
        "1", "true", "yes", "on",
    }
    if not enabled or not history:
        return ContextResult(
            original_query=query,
            contextualized_query=query,
            strategy="disabled",
            context_used=False,
        )

    max_turns = int(os.getenv("KB_CONVERSATION_MAX_TURNS", "5") or "5")
    strategy = (os.getenv("KB_CONVERSATION_STRATEGY", "rule_based") or "rule_based").strip().lower()

    if strategy == "llm":
        return _contextualize_llm(query, history, max_turns)
    return _contextualize_rule_based(query, history, max_turns)
