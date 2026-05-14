"""Tests for SSE streaming search endpoint."""

import json
import os
import pytest
from unittest.mock import patch, MagicMock

os.environ.setdefault("RAGFLOW_API_BASE", "http://localhost:9380")
os.environ.setdefault("RAGFLOW_API_KEY", "test-key")
os.environ.setdefault("KB_AUTH_MODE", "none")
os.environ.setdefault("KB_NAMESPACE_CONFIG", "/dev/null")
os.environ.setdefault("KB_DATASETS_CONFIG", "/dev/null")
os.environ.setdefault("KB_DOC_ACL_ENABLED", "false")
os.environ.setdefault("KB_FEEDBACK_ENABLED", "false")
os.environ.setdefault("KB_GROUNDING_ENABLED", "false")

from fastapi.testclient import TestClient


@pytest.fixture
def client():
    from app.api.http import app
    return TestClient(app)


class TestStreamingEndpoint:
    @patch("app.api.http.run_search")
    def test_stream_returns_sse(self, mock_search, client):
        from app.core.models import SearchItem, SearchResponse
        mock_search.return_value = SearchResponse(
            items=[
                SearchItem(
                    source="ragflow", kb_namespace="test", dataset_id="ds1",
                    doc_id="d1", chunk_id="c1", score=0.9,
                    title="Test Doc", quote="test content",
                ),
            ],
            error="",
            meta={"merge": {"elapsed_ms": 42}},
        )

        response = client.post(
            "/kb/search/stream",
            json={
                "query": "test query",
                "dataset_ids": ["ds1"],
                "sources": ["ragflow"],
            },
            headers={"X-Tenant-Id": "t1"},
        )

        assert response.status_code == 200
        assert "text/event-stream" in response.headers.get("content-type", "")

        lines = response.text.strip().split("\n")
        events = []
        current_event = {}
        for line in lines:
            if line.startswith("event: "):
                current_event["type"] = line[7:]
            elif line.startswith("data: "):
                current_event["data"] = line[6:]
                events.append(current_event)
                current_event = {}

        event_types = [e["type"] for e in events]
        assert "item" in event_types
        assert "meta" in event_types
        assert "done" in event_types

        item_event = next(e for e in events if e["type"] == "item")
        item_data = json.loads(item_event["data"])
        assert item_data["doc_id"] == "d1"

    @patch("app.api.http.run_search")
    def test_stream_error(self, mock_search, client):
        mock_search.side_effect = ValueError("invalid request")

        response = client.post(
            "/kb/search/stream",
            json={
                "query": "test",
                "dataset_ids": ["ds1"],
                "sources": ["ragflow"],
            },
            headers={"X-Tenant-Id": "t1"},
        )

        assert response.status_code == 200
        assert "error" in response.text
        assert "done" in response.text
