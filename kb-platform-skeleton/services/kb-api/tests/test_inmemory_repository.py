"""Tests for metadata.repository — InMemoryMetadataRepository."""

from __future__ import annotations

import os
import tempfile
from datetime import datetime, timedelta

import pytest

from app.metadata.repository import InMemoryMetadataRepository


@pytest.fixture()
def repo(tmp_path):
    os.environ["KB_METADATA_REPO_PATH"] = str(tmp_path / "repo.json")
    r = InMemoryMetadataRepository()
    yield r
    os.environ.pop("KB_METADATA_REPO_PATH", None)


class TestFileRecordCRUD:
    def test_create_and_get(self, repo: InMemoryMetadataRepository):
        record = repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="doc.pdf", ext="pdf", size_bytes=1024, sha256="abc",
            storage_path="/data/f1", created_by="user1",
            tag_ids=["tag1"], attributes={"doc_type": "pdf"},
        )
        assert record.file_id == "f1"
        fetched = repo.get_file("f1")
        assert fetched is not None
        assert fetched.sha256 == "abc"

    def test_find_by_sha(self, repo: InMemoryMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="sha_a",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        assert repo.find_file_by_sha("t1", "s1", "sha_a") is not None
        assert repo.find_file_by_sha("t1", "s1", "sha_b") is None


class TestSoftDelete:
    def test_soft_delete(self, repo: InMemoryMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        assert repo.soft_delete_file("f1") is True
        f = repo.get_file("f1")
        assert f is not None
        assert f.is_deleted is True
        assert repo.soft_delete_file("f1") is False  # already deleted

    def test_mark_versions_deleted(self, repo: InMemoryMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1", storage_path="/a", ingest_engine="ragflow", status="STORED",
        )
        count = repo.mark_versions_deleted("f1")
        assert count == 1

    def test_list_and_delete_document_ids(self, repo: InMemoryMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        v = repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1", storage_path="/a", ingest_engine="ragflow", status="READY",
        )
        repo.record_document_index(
            tenant_id="t1", space_id="s1", ingest_engine="ragflow",
            dataset_id="ds1", doc_id="doc_a", file_version_id=v.file_version_id,
        )
        docs = repo.list_document_ids_for_file("f1")
        assert len(docs) == 1

        deleted = repo.delete_document_index_for_file("f1")
        assert deleted == 1
        assert repo.list_document_ids_for_file("f1") == []


class TestIngestJobs:
    def test_enqueue_and_claim(self, repo: InMemoryMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        assert job.status == "PENDING"

        claimed = repo.claim_next_job()
        assert claimed is not None
        assert claimed.status == "RUNNING"

    def test_dead_letter(self, repo: InMemoryMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        repo.record_job_dead(job.job_id, error="fatal error")
        dls = repo.list_deadletters()
        assert len(dls) == 1


class TestHealthCheck:
    def test_passes(self, repo: InMemoryMetadataRepository):
        assert repo.health_check() is True
