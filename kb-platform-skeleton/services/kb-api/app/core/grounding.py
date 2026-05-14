from __future__ import annotations

"""Answer grounding — verify citations are supported by retrieved evidence.

Provides two approaches:
- lexical: Fast token-overlap scoring (no external dependency)
- llm: Use LLM to verify claim-evidence alignment (highest quality)

Produces a GroundingReport with per-citation support scores and an overall
grounding_score. Downstream consumers can use this to flag potential
hallucinations or weak citations.

Environment variables:
- KB_GROUNDING_ENABLED: true/false (default: true)
- KB_GROUNDING_MODE: lexical|llm (default: lexical)
- KB_GROUNDING_MIN_SCORE: minimum support score to consider grounded (default: 0.3)
- KB_GROUNDING_LLM_URL: LLM endpoint for llm mode
- KB_GROUNDING_LLM_MODEL: model name
"""

import logging
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.grounding")


@dataclass
class CitationGrounding:
    """Grounding assessment for a single citation."""
    index: int
    doc_id: str
    chunk_id: str
    support_score: float
    evidence_snippet: str = ""
    status: str = "grounded"  # grounded | weak | unsupported


@dataclass
class GroundingReport:
    """Overall grounding report for a search response."""
    grounding_score: float
    total_citations: int
    grounded_count: int
    weak_count: int
    unsupported_count: int
    citations: List[CitationGrounding] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)


def _is_enabled() -> bool:
    return (os.getenv("KB_GROUNDING_ENABLED", "true") or "true").strip().lower() in {
        "1", "true", "yes", "on",
    }


def _min_score() -> float:
    return float(os.getenv("KB_GROUNDING_MIN_SCORE", "0.3") or "0.3")


_WORD_RE = re.compile(r"[0-9A-Za-z_]+", re.UNICODE)


def _tokenize(text: str) -> List[str]:
    if not text:
        return []
    text = text.lower()
    tokens = _WORD_RE.findall(text)
    for ch in text:
        code = ord(ch)
        if 0x4E00 <= code <= 0x9FFF:
            tokens.append(ch)
    return tokens


def _lexical_support(query: str, evidence: str) -> float:
    """Compute how well the evidence supports/covers the query (0-1)."""
    q_tokens = set(_tokenize(query))
    e_tokens = set(_tokenize(evidence))
    if not q_tokens:
        return 0.0
    overlap = q_tokens & e_tokens
    coverage = len(overlap) / len(q_tokens)
    phrase_bonus = 0.15 if query.lower()[:10] in evidence.lower() else 0.0
    return min(1.0, coverage + phrase_bonus)


def _classify(score: float, threshold: float) -> str:
    if score >= threshold:
        return "grounded"
    if score >= threshold * 0.5:
        return "weak"
    return "unsupported"


def assess_grounding_lexical(
    query: str,
    items: List[Dict[str, Any]],
    threshold: float,
) -> GroundingReport:
    """Assess grounding using lexical overlap."""
    citations: List[CitationGrounding] = []
    for i, item in enumerate(items):
        evidence_parts = []
        if item.get("title"):
            evidence_parts.append(str(item["title"]))
        if item.get("quote"):
            evidence_parts.append(str(item["quote"]))
        evidence = " ".join(evidence_parts)
        score = _lexical_support(query, evidence)
        status = _classify(score, threshold)
        citations.append(CitationGrounding(
            index=i,
            doc_id=str(item.get("doc_id", "")),
            chunk_id=str(item.get("chunk_id", "")),
            support_score=round(score, 4),
            evidence_snippet=evidence[:200],
            status=status,
        ))

    grounded = sum(1 for c in citations if c.status == "grounded")
    weak = sum(1 for c in citations if c.status == "weak")
    unsupported = sum(1 for c in citations if c.status == "unsupported")
    total = len(citations)
    overall = round(grounded / max(1, total), 4)

    return GroundingReport(
        grounding_score=overall,
        total_citations=total,
        grounded_count=grounded,
        weak_count=weak,
        unsupported_count=unsupported,
        citations=citations,
        meta={"mode": "lexical", "threshold": threshold},
    )


def assess_grounding_llm(
    query: str,
    items: List[Dict[str, Any]],
    threshold: float,
) -> GroundingReport:
    """Assess grounding using LLM verification."""
    llm_url = (os.getenv("KB_GROUNDING_LLM_URL", "") or "").strip()
    llm_model = (os.getenv("KB_GROUNDING_LLM_MODEL", "") or "").strip()

    if not llm_url:
        return assess_grounding_lexical(query, items, threshold)

    try:
        evidence_texts = []
        for i, item in enumerate(items):
            parts = []
            if item.get("title"):
                parts.append(f"[{i+1}] {item['title']}")
            if item.get("quote"):
                parts.append(item["quote"])
            evidence_texts.append("\n".join(parts) or f"[{i+1}] (no content)")

        prompt = (
            "你是一个事实核查助手。请判断以下检索证据对用户查询的支撑程度。\n\n"
            f"用户查询：{query}\n\n"
            "检索到的证据：\n" + "\n\n".join(evidence_texts) + "\n\n"
            "请对每条证据给出支撑评分（0-1），格式为 JSON 数组：\n"
            '[{"index": 0, "score": 0.9, "reason": "..."}, ...]\n'
            "只输出 JSON，不要解释。"
        )

        from .llm_client import call_llm_chat
        content = call_llm_chat(
            url=llm_url,
            model=llm_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.1,
            timeout_sec=float(os.getenv("KB_GROUNDING_LLM_TIMEOUT_SEC", "8") or "8"),
            api_key_env="KB_GROUNDING_LLM_API_KEY",
        ) or ""

        import json
        try:
            scores_data = json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r"\[.*\]", content, re.DOTALL)
            if match:
                scores_data = json.loads(match.group())
            else:
                return assess_grounding_lexical(query, items, threshold)

        citations: List[CitationGrounding] = []
        score_map = {int(s.get("index", -1)): float(s.get("score", 0)) for s in scores_data if isinstance(s, dict)}

        for i, item in enumerate(items):
            score = score_map.get(i, 0.0)
            evidence = " ".join(filter(None, [str(item.get("title", "")), str(item.get("quote", ""))]))
            citations.append(CitationGrounding(
                index=i,
                doc_id=str(item.get("doc_id", "")),
                chunk_id=str(item.get("chunk_id", "")),
                support_score=round(score, 4),
                evidence_snippet=evidence[:200],
                status=_classify(score, threshold),
            ))

        grounded = sum(1 for c in citations if c.status == "grounded")
        weak = sum(1 for c in citations if c.status == "weak")
        unsupported = sum(1 for c in citations if c.status == "unsupported")
        total = len(citations)

        return GroundingReport(
            grounding_score=round(grounded / max(1, total), 4),
            total_citations=total,
            grounded_count=grounded,
            weak_count=weak,
            unsupported_count=unsupported,
            citations=citations,
            meta={"mode": "llm"},
        )

    except Exception as exc:
        LOGGER.warning("LLM grounding failed, falling back to lexical: %s", exc)
        return assess_grounding_lexical(query, items, threshold)


def assess_grounding(
    query: str,
    items: List[Dict[str, Any]],
) -> Optional[GroundingReport]:
    """Public API: assess grounding for search results."""
    if not _is_enabled() or not items:
        return None

    threshold = _min_score()
    mode = (os.getenv("KB_GROUNDING_MODE", "lexical") or "lexical").strip().lower()

    if mode == "llm":
        return assess_grounding_llm(query, items, threshold)
    return assess_grounding_lexical(query, items, threshold)
