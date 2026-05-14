"""Tests for batch operations API (batch delete and batch reingest)."""

from __future__ import annotations

import io
import os
import tempfile
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path):
    os.environ["KB_AUTH_MODE"] = "off"
    os.environ["KB_METADATA_BACKEND"] = "memory"
    os.environ["KB_SEARCH_CACHE_ENABLED"] = "false"
    os.environ["KB_QUOTA_ENABLED"] = "false"
    os.environ["KB_STORAGE_ROOT"] = str(tmp_path)

    from app.metadata import repository as repo_mod
    repo_mod._repo_instance = None

    from app.api.http import app
    return TestClient(app)


HEADERS = {"X-Tenant-Id": "t1", "X-Space-Id": "s1", "X-User-Id": "u1"}


def _upload(client, filename="test.txt", content=b"hello"):
    return client.post(
        "/api/kb/files:upload",
        headers=HEADERS,
        files={"file": (filename, io.BytesIO(content), "text/plain")},
        data={"dataset_id": "ds1", "conflict": "skip"},
    )


class TestBatchDelete:
    def test_batch_delete_success(self, client):
        r1 = _upload(client, "a.txt", b"aaa")
        r2 = _upload(client, "b.txt", b"bbb")
        fid1 = r1.json()["file_id"]
        fid2 = r2.json()["file_id"]

        resp = client.post(
            "/api/kb/files:batch_delete",
            headers=HEADERS,
            json={"file_ids": [fid1, fid2]},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] == 2
        assert body["succeeded"] == 2
        assert body["failed"] == 0

    def test_batch_delete_not_found(self, client):
        resp = client.post(
            "/api/kb/files:batch_delete",
            headers=HEADERS,
            json={"file_ids": ["nonexistent"]},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["failed"] == 1
        assert body["results"][0]["status"] == "not_found"

    def test_batch_delete_already_deleted(self, client):
        r = _upload(client, "c.txt", b"ccc")
        fid = r.json()["file_id"]
        client.delete(f"/api/kb/files/{fid}", headers=HEADERS)

        resp = client.post(
            "/api/kb/files:batch_delete",
            headers=HEADERS,
            json={"file_ids": [fid]},
        )
        assert resp.status_code == 200
        assert resp.json()["results"][0]["status"] == "already_deleted"


class TestBatchReingest:
    def test_batch_reingest_success(self, client):
        r = _upload(client, "d.txt", b"ddd")
        fid = r.json()["file_id"]

        resp = client.post(
            "/api/kb/files:batch_reingest",
            headers=HEADERS,
            json={"file_ids": [fid]},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] == 1
        assert body["succeeded"] == 1
        assert body["results"][0]["job_id"] is not None

    def test_batch_reingest_not_found(self, client):
        resp = client.post(
            "/api/kb/files:batch_reingest",
            headers=HEADERS,
            json={"file_ids": ["nonexistent"]},
        )
        assert resp.status_code == 200
        assert resp.json()["results"][0]["status"] == "not_found"

    def test_batch_reingest_deleted_file_skipped(self, client):
        r = _upload(client, "e.txt", b"eee")
        fid = r.json()["file_id"]
        client.delete(f"/api/kb/files/{fid}", headers=HEADERS)

        resp = client.post(
            "/api/kb/files:batch_reingest",
            headers=HEADERS,
            json={"file_ids": [fid]},
        )
        assert resp.status_code == 200
        assert resp.json()["results"][0]["status"] == "skipped"
