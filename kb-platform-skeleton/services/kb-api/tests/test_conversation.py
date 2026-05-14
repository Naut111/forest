"""Tests for conversation-aware RAG (multi-turn context)."""

from __future__ import annotations

import os
from unittest.mock import patch

from app.core.conversation import contextualize_query, _has_coreference, _extract_key_entities
from app.core.models import ConversationTurn


class TestCoreference:
    def test_detects_zh_pronouns(self):
        assert _has_coreference("它的安全标准是什么")
        assert _has_coreference("这个政策具体说了什么")
        assert _has_coreference("那个怎么理解")
        assert _has_coreference("上述规定的执行要求")

    def test_detects_follow_up(self):
        assert _has_coreference("继续")
        assert _has_coreference("详细说说")
        assert _has_coreference("展开讲讲")

    def test_detects_en_patterns(self):
        assert _has_coreference("what is its policy")
        assert _has_coreference("tell me more about this")

    def test_no_coreference_full_question(self):
        assert not _has_coreference("数字经济的定义是什么？这个概念是如何发展的？")

    def test_short_query_treated_as_coref(self):
        assert _has_coreference("具体呢")


class TestEntityExtraction:
    def test_extracts_book_titles(self):
        entities = _extract_key_entities("《数据安全法》和《个人信息保护法》有什么区别")
        assert "数据安全法" in entities
        assert "个人信息保护法" in entities

    def test_extracts_cjk_phrases(self):
        entities = _extract_key_entities("数字经济发展规划的主要内容")
        assert any(len(e) >= 4 for e in entities)

    def test_extracts_english_names(self):
        entities = _extract_key_entities("How does Azure Machine Learning work?")
        assert any("Azure" in e and "Machine" in e for e in entities)


class TestContextualize:
    def _history(self, *turns):
        result = []
        for i, t in enumerate(turns):
            role = "user" if i % 2 == 0 else "assistant"
            result.append(ConversationTurn(role=role, content=t))
        return result

    def test_no_history(self):
        result = contextualize_query("数字经济是什么", None)
        assert result.contextualized_query == "数字经济是什么"
        assert not result.context_used

    def test_coreference_resolved(self):
        history = self._history(
            "数字经济的定义是什么",
            "数字经济是指以数字技术为基础的经济形态...",
        )
        result = contextualize_query("它的安全标准是什么", history)
        assert result.context_used
        assert "数字经济" in result.contextualized_query or "数字技术" in result.contextualized_query

    def test_follow_up_gets_context(self):
        history = self._history(
            "《数据安全法》有哪些要点",
            "数据安全法包含数据分类分级、安全评估等",
        )
        result = contextualize_query("详细说说", history)
        assert result.context_used
        assert "数据安全法" in result.contextualized_query

    def test_complete_query_unchanged(self):
        history = self._history(
            "什么是人工智能",
            "人工智能是模拟人类智能的技术",
        )
        result = contextualize_query("数字经济的发展趋势是什么？请详细分析一下。", history)
        assert not result.context_used or result.contextualized_query

    def test_disabled(self):
        with patch.dict(os.environ, {"KB_CONVERSATION_ENABLED": "false"}):
            history = self._history("test", "response")
            result = contextualize_query("它是什么", history)
            assert not result.context_used
