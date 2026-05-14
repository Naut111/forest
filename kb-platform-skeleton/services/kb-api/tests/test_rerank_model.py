"""Tests for cross-encoder rerank model integration."""

from __future__ import annotations

from app.core.rerank import (
    LexicalPlugin,
    ModelPlugin,
    RerankConfig,
    _detect_format,
    _build_documents,
    load_rerank_config,
    rerank_items,
)
from app.core.models import SearchItem, SearchRequest


def _make_item(title: str, quote: str, score: float) -> SearchItem:
    return SearchItem(
        source="ragflow",
        kb_namespace="test",
        dataset_id="ds1",
        doc_id=f"doc_{title}",
        chunk_id=f"chunk_{title}",
        score=score,
        title=title,
        quote=quote,
    )


def _make_req(query: str) -> SearchRequest:
    return SearchRequest(
        query=query,
        dataset_ids=["ds1"],
        sources=["ragflow"],
        topk=5,
    )


class TestFormatDetection:
    def test_cohere_url(self):
        assert _detect_format("https://api.cohere.ai/v2/rerank") == "cohere"

    def test_jina_url(self):
        assert _detect_format("https://api.jina.ai/v1/rerank") == "jina"

    def test_tei_localhost(self):
        assert _detect_format("http://localhost:8080/rerank") == "tei"

    def test_generic_url(self):
        assert _detect_format("https://my-rerank-service.com/api") == "openai"


class TestBuildDocuments:
    def test_builds_from_title_quote(self):
        items = [_make_item("Title A", "Quote A", 0.9)]
        docs = _build_documents(items)
        assert len(docs) == 1
        assert "Title A" in docs[0]
        assert "Quote A" in docs[0]

    def test_fallback_to_doc_id(self):
        item = SearchItem(
            source="ragflow", kb_namespace="test", dataset_id="ds1",
            doc_id="doc_x", chunk_id="c_x", score=0.5,
        )
        docs = _build_documents([item])
        assert docs[0] == "doc_x"


class TestModelPluginFallback:
    def test_no_url_returns_zeros(self):
        plugin = ModelPlugin(url="", model_name="", timeout_sec=5)
        items = [_make_item("a", "b", 0.9)]
        scores = plugin.score("test query", items)
        assert scores == [0.0]

    def test_invalid_url_falls_back_to_lexical(self):
        plugin = ModelPlugin(
            url="http://definitely-not-real-host-12345.invalid/rerank",
            model_name="test",
            timeout_sec=0.5,
        )
        items = [_make_item("数字经济", "数字经济的定义", 0.9)]
        scores = plugin.score("数字经济", items)
        assert len(scores) == 1
        assert scores[0] >= 0.0  # should get lexical fallback, not crash


class TestParseIndexScore:
    def test_standard_format(self):
        results = [
            {"index": 0, "score": 0.95},
            {"index": 1, "score": 0.80},
            {"index": 2, "score": 0.60},
        ]
        scores = ModelPlugin._parse_index_score(results, 3)
        assert scores == [0.95, 0.80, 0.60]

    def test_relevance_score_key(self):
        results = [
            {"index": 0, "relevance_score": 0.99},
            {"index": 1, "relevance_score": 0.70},
        ]
        scores = ModelPlugin._parse_index_score(results, 2, score_key="relevance_score")
        assert scores == [0.99, 0.70]

    def test_missing_indices(self):
        results = [{"index": 0, "score": 0.9}]
        scores = ModelPlugin._parse_index_score(results, 3)
        assert scores == [0.9, 0.0, 0.0]

    def test_out_of_range_index(self):
        results = [{"index": 99, "score": 0.9}]
        scores = ModelPlugin._parse_index_score(results, 2)
        assert scores == [0.0, 0.0]


class TestRerankIntegration:
    def test_lexical_rerank(self):
        items = [
            _make_item("数字经济", "数字经济的发展趋势", 0.8),
            _make_item("人工智能", "AI技术的应用", 0.9),
        ]
        req = _make_req("数字经济")
        reranked, meta = rerank_items(req, items)
        assert meta["applied"]
        assert meta["mode"] == "lexical"
        assert reranked[0].title == "数字经济"

    def test_rerank_config_has_new_fields(self):
        cfg = load_rerank_config()
        assert hasattr(cfg, "model_format")
        assert hasattr(cfg, "model_api_key")
        assert cfg.model_format in {"auto", "tei", "cohere", "jina", "openai"}
