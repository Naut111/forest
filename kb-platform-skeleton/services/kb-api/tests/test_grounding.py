"""Tests for answer grounding module."""

import os
import pytest

os.environ.setdefault("KB_GROUNDING_ENABLED", "true")
os.environ.setdefault("KB_GROUNDING_MODE", "lexical")


from app.core.grounding import (
    _lexical_support,
    _classify,
    assess_grounding_lexical,
    assess_grounding,
    CitationGrounding,
    GroundingReport,
)


class TestLexicalSupport:
    def test_full_overlap(self):
        score = _lexical_support("hello world", "hello world and more")
        assert score > 0.8

    def test_no_overlap(self):
        score = _lexical_support("alpha beta", "gamma delta epsilon")
        assert score == 0.0

    def test_partial_overlap(self):
        score = _lexical_support("data analysis python", "analysis of data")
        assert 0.3 < score < 1.0

    def test_empty_query(self):
        score = _lexical_support("", "some evidence")
        assert score == 0.0

    def test_cjk_overlap(self):
        score = _lexical_support("数字经济发展", "数字经济的发展趋势")
        assert score > 0.3

    def test_phrase_bonus(self):
        s1 = _lexical_support("hello world test", "hello world test is great")
        s2 = _lexical_support("hello world test", "test world hello great")
        assert s1 >= s2


class TestClassify:
    def test_grounded(self):
        assert _classify(0.8, 0.3) == "grounded"

    def test_weak(self):
        assert _classify(0.2, 0.3) == "weak"

    def test_unsupported(self):
        assert _classify(0.05, 0.3) == "unsupported"


class TestAssessGroundingLexical:
    def test_basic_assessment(self):
        items = [
            {"doc_id": "d1", "chunk_id": "c1", "title": "digital economy overview", "quote": "the digital economy is growing"},
            {"doc_id": "d2", "chunk_id": "c2", "title": "weather forecast", "quote": "sunny day tomorrow"},
        ]
        report = assess_grounding_lexical("digital economy trends", items, 0.3)
        assert isinstance(report, GroundingReport)
        assert report.total_citations == 2
        assert report.grounded_count >= 1

    def test_empty_items(self):
        report = assess_grounding_lexical("test query", [], 0.3)
        assert report.total_citations == 0
        assert report.grounding_score == 0.0


class TestAssessGrounding:
    def test_disabled(self, monkeypatch):
        monkeypatch.setenv("KB_GROUNDING_ENABLED", "false")
        result = assess_grounding("test", [{"doc_id": "d1", "chunk_id": "c1"}])
        assert result is None

    def test_enabled_lexical(self, monkeypatch):
        monkeypatch.setenv("KB_GROUNDING_ENABLED", "true")
        monkeypatch.setenv("KB_GROUNDING_MODE", "lexical")
        items = [
            {"doc_id": "d1", "chunk_id": "c1", "title": "test data", "quote": "test query relevant content"},
        ]
        result = assess_grounding("test query", items)
        assert result is not None
        assert result.total_citations == 1
        assert result.meta["mode"] == "lexical"

    def test_empty_items_returns_none(self, monkeypatch):
        monkeypatch.setenv("KB_GROUNDING_ENABLED", "true")
        result = assess_grounding("test", [])
        assert result is None
