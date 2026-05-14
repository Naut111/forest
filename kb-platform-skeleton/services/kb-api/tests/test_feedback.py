"""Tests for user feedback loop module."""

import os
import pytest

from app.core.feedback import FeedbackStore, FeedbackStats, FeedbackEntry


@pytest.fixture
def store(tmp_path):
    db_path = str(tmp_path / "feedback_test.db")
    return FeedbackStore(db_path=db_path, enabled=True)


class TestFeedbackStore:
    def test_submit_and_stats(self, store):
        fid = store.submit(rating="up", query="test query", tenant_id="t1")
        assert fid
        store.submit(rating="down", query="bad query", tenant_id="t1")
        store.submit(rating="up", query="good query", tenant_id="t1")

        stats = store.get_stats(tenant_id="t1")
        assert stats.total == 3
        assert stats.up == 2
        assert stats.down == 1
        assert stats.neutral == 0
        assert stats.satisfaction_rate == pytest.approx(2 / 3, abs=0.01)

    def test_submit_with_details(self, store):
        fid = store.submit(
            rating="down",
            query="complex query",
            tenant_id="t1",
            comment="results were irrelevant",
            relevance_scores=[0.1, 0.2, 0.3],
            cited_doc_ids=["doc1", "doc2"],
        )
        assert fid
        entries = store.query_recent(tenant_id="t1", rating="down")
        assert len(entries) == 1
        assert entries[0].comment == "results were irrelevant"
        assert entries[0].relevance_scores == [0.1, 0.2, 0.3]
        assert entries[0].cited_doc_ids == ["doc1", "doc2"]

    def test_query_recent(self, store):
        for i in range(5):
            store.submit(rating="up" if i % 2 == 0 else "down", query=f"q{i}", tenant_id="t1")

        all_entries = store.query_recent(tenant_id="t1")
        assert len(all_entries) == 5

        up_only = store.query_recent(tenant_id="t1", rating="up")
        assert len(up_only) == 3

    def test_tenant_isolation(self, store):
        store.submit(rating="up", query="q1", tenant_id="t1")
        store.submit(rating="down", query="q2", tenant_id="t2")

        stats_t1 = store.get_stats(tenant_id="t1")
        assert stats_t1.total == 1
        assert stats_t1.up == 1

        stats_t2 = store.get_stats(tenant_id="t2")
        assert stats_t2.total == 1
        assert stats_t2.down == 1

    def test_disabled_store(self, tmp_path):
        store = FeedbackStore(db_path=str(tmp_path / "no.db"), enabled=False)
        fid = store.submit(rating="up", query="test")
        assert fid == ""
        stats = store.get_stats()
        assert stats.total == 0
        entries = store.query_recent()
        assert entries == []

    def test_invalid_rating_normalized(self, store):
        store.submit(rating="invalid", query="test", tenant_id="t1")
        stats = store.get_stats(tenant_id="t1")
        assert stats.neutral == 1

    def test_stats_empty(self, store):
        stats = store.get_stats(tenant_id="nonexistent")
        assert stats.total == 0
        assert stats.satisfaction_rate == 0.0

    def test_limit_works(self, store):
        for i in range(10):
            store.submit(rating="up", query=f"q{i}", tenant_id="t1")
        entries = store.query_recent(tenant_id="t1", limit=3)
        assert len(entries) == 3
