"""Tests for query rewriting / expansion / decomposition."""

from __future__ import annotations

from app.core.query_rewriter import (
    KeywordExpandStrategy,
    RewriteConfig,
    SubQueryStrategy,
    rewrite_query,
)


def _config(**overrides) -> RewriteConfig:
    defaults = dict(
        enabled=True,
        strategies=["keyword_expand"],
        llm_url="",
        llm_model="",
        llm_timeout_sec=5,
        max_expansions=5,
    )
    defaults.update(overrides)
    return RewriteConfig(**defaults)


class TestKeywordExpand:
    def test_expands_known_terms(self):
        strategy = KeywordExpandStrategy()
        result = strategy.rewrite("数字经济的政策有哪些", _config())
        assert len(result.expansions) > 0
        assert result.rewritten_query != result.original_query
        assert "数字经济" in result.original_query

    def test_no_expansion_for_unknown(self):
        strategy = KeywordExpandStrategy()
        result = strategy.rewrite("xyz completely unknown query", _config())
        assert len(result.expansions) == 0
        assert result.rewritten_query == result.original_query

    def test_respects_max_expansions(self):
        strategy = KeywordExpandStrategy()
        result = strategy.rewrite("数字经济的政策安全标准", _config(max_expansions=2))
        assert len(result.expansions) <= 2

    def test_english_expansion(self):
        strategy = KeywordExpandStrategy()
        result = strategy.rewrite("data security policy", _config())
        assert len(result.expansions) > 0


class TestSubQuery:
    def test_decomposes_multi_question(self):
        strategy = SubQueryStrategy()
        result = strategy.rewrite("数字经济是什么？安全标准有哪些？", _config())
        assert len(result.sub_queries) == 2

    def test_decomposes_conjunction(self):
        strategy = SubQueryStrategy()
        result = strategy.rewrite("数字经济的定义以及安全标准的要求", _config())
        assert len(result.sub_queries) >= 2

    def test_no_decompose_simple(self):
        strategy = SubQueryStrategy()
        result = strategy.rewrite("数字经济是什么", _config())
        assert len(result.sub_queries) <= 1


class TestRewriteOrchestrator:
    def test_disabled(self):
        result = rewrite_query("test query", _config(enabled=False))
        assert result.rewritten_query == "test query"
        assert result.meta.get("enabled") is False

    def test_keyword_expand_default(self):
        result = rewrite_query("数字经济政策", _config())
        assert result.rewritten_query != ""
        assert "keyword_expand" in result.strategy_applied

    def test_multi_strategy(self):
        result = rewrite_query(
            "数字经济是什么？安全标准有哪些？",
            _config(strategies=["keyword_expand", "sub_query"]),
        )
        assert "keyword_expand" in result.strategy_applied
        assert "sub_query" in result.strategy_applied
        assert len(result.sub_queries) >= 2

    def test_unknown_strategy_skipped(self):
        result = rewrite_query("test", _config(strategies=["nonexistent"]))
        assert result.rewritten_query == "test"

    def test_llm_strategy_without_url_skips(self):
        result = rewrite_query("test", _config(strategies=["llm"], llm_url=""))
        assert "llm" in str(result.meta) or "rewrite" in str(result.meta)
