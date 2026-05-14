"""Tests for metadata.sqlite_repository — SQLite-backed persistence."""

from __future__ import annotations

import os
import tempfile
from datetime import datetime, timedelta

import pytest

from app.metadata.repository import (
    DocumentIndexRecord,
    FileRecord,
    FileVersionRecord,
    IngestDeadLetterRecord,
    IngestJobRecord,
)
from app.metadata.sqlite_repository import SqliteMetadataRepository


@pytest.fixture()
def repo(tmp_path):
    db_path = str(tmp_path / "test_metadata.db")
    return SqliteMetadataRepository(db_path=db_path)


class TestFileRecordCRUD:
    def test_create_and_get(self, repo: SqliteMetadataRepository):
        record = repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="doc.pdf", ext="pdf", size_bytes=1024, sha256="abc123",
            storage_path="/data/f1/doc.pdf", created_by="user1",
            tag_ids=["tag1"], attributes={"doc_type": "pdf"},
        )
        assert record.file_id == "f1"
        assert record.tenant_id == "t1"
        assert record.is_deleted is False
        assert record.tag_ids == ["tag1"]

        fetched = repo.get_file("f1")
        assert fetched is not None
        assert fetched.file_id == "f1"
        assert fetched.sha256 == "abc123"
        assert fetched.attributes == {"doc_type": "pdf"}

    def test_get_nonexistent(self, repo: SqliteMetadataRepository):
        assert repo.get_file("nope") is None

    def test_find_by_sha(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="sha_a",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        found = repo.find_file_by_sha("t1", "s1", "sha_a")
        assert found is not None
        assert found.file_id == "f1"

        assert repo.find_file_by_sha("t1", "s1", "sha_b") is None
        assert repo.find_file_by_sha("t2", "s1", "sha_a") is None

    def test_list_names_in_folder(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id="folder1",
            original_name="a.pdf", ext="pdf", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f2", folder_id="folder1",
            original_name="b.pdf", ext="pdf", size_bytes=10, sha256="s2",
            storage_path="/b", created_by=None, tag_ids=[], attributes={},
        )
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f3", folder_id=None,
            original_name="c.pdf", ext="pdf", size_bytes=10, sha256="s3",
            storage_path="/c", created_by=None, tag_ids=[], attributes={},
        )
        names = repo.list_names_in_folder("t1", "s1", "folder1")
        assert sorted(names) == ["a.pdf", "b.pdf"]

        names_root = repo.list_names_in_folder("t1", "s1", None)
        assert names_root == ["c.pdf"]


class TestFileAttributes:
    def test_replace(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={"k": "v"},
        )
        updated = repo.update_file_attributes("f1", attributes={"new": "val"}, mode="replace")
        assert updated is not None
        assert updated.attributes == {"new": "val"}

    def test_merge(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={"k1": "v1"},
        )
        updated = repo.update_file_attributes("f1", attributes={"k2": "v2"}, mode="merge")
        assert updated is not None
        assert updated.attributes == {"k1": "v1", "k2": "v2"}

    def test_update_nonexistent(self, repo: SqliteMetadataRepository):
        assert repo.update_file_attributes("nope", attributes={"k": "v"}) is None


class TestSoftDelete:
    def test_soft_delete_file(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        assert repo.soft_delete_file("f1") is True
        f = repo.get_file("f1")
        assert f is not None
        assert f.is_deleted is True

        # find_by_sha should not return deleted files
        assert repo.find_file_by_sha("t1", "s1", "s1") is None

        # double-delete returns False
        assert repo.soft_delete_file("f1") is False


class TestFileVersionCRUD:
    def test_create_and_list(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        v1 = repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1", storage_path="/a", ingest_engine="ragflow", status="STORED",
        )
        assert v1.version == 1
        assert v1.status == "STORED"

        v2 = repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1b", storage_path="/a2", ingest_engine="ragflow", status="STORED",
            replaces_file_version_id=v1.file_version_id,
        )
        assert v2.version == 2

        # v1 should be superseded
        v1_updated = repo.get_file_version(v1.file_version_id)
        assert v1_updated is not None
        assert v1_updated.lifecycle_status == "superseded"
        assert v1_updated.superseded_by_file_version_id == v2.file_version_id

        versions = repo.list_file_versions("f1")
        assert len(versions) == 2

    def test_update_status(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        v = repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1", storage_path="/a", ingest_engine="ragflow", status="STORED",
        )
        repo.update_file_version_status(v.file_version_id, "READY")
        updated = repo.get_file_version(v.file_version_id)
        assert updated is not None
        assert updated.status == "READY"

    def test_mark_versions_deleted(self, repo: SqliteMetadataRepository):
        repo.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=[], attributes={},
        )
        repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1", storage_path="/a", ingest_engine="ragflow", status="STORED",
        )
        repo.create_file_version(
            tenant_id="t1", space_id="s1", file_id="f1", dataset_id="ds1",
            sha256="s1b", storage_path="/a2", ingest_engine="ragflow", status="READY",
        )
        count = repo.mark_versions_deleted("f1")
        assert count == 2
        for v in repo.list_file_versions("f1"):
            assert v.status == "DELETED"
            assert v.lifecycle_status == "deleted"


class TestIngestJobCRUD:
    def test_enqueue_and_get(self, repo: SqliteMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        assert job.status == "PENDING"
        assert job.attempts == 0

        fetched = repo.get_job(job.job_id)
        assert fetched is not None
        assert fetched.job_id == job.job_id

    def test_claim_next_job(self, repo: SqliteMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        claimed = repo.claim_next_job()
        assert claimed is not None
        assert claimed.job_id == job.job_id
        assert claimed.status == "RUNNING"

        # No more jobs to claim
        assert repo.claim_next_job() is None

    def test_update_job_status(self, repo: SqliteMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        repo.update_job_status(job.job_id, "COMPLETED")
        updated = repo.get_job(job.job_id)
        assert updated is not None
        assert updated.status == "COMPLETED"

    def test_record_job_retry(self, repo: SqliteMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        next_run = datetime.utcnow() + timedelta(seconds=30)
        repo.record_job_retry(job.job_id, error="transient failure", next_run_at=next_run)
        updated = repo.get_job(job.job_id)
        assert updated is not None
        assert updated.status == "RETRYING"
        assert updated.attempts == 1
        assert updated.last_error == "transient failure"

    def test_record_job_dead(self, repo: SqliteMetadataRepository):
        job = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        repo.record_job_dead(job.job_id, error="permanent failure")
        updated = repo.get_job(job.job_id)
        assert updated is not None
        assert updated.status == "DEAD"

        dls = repo.list_deadletters()
        assert len(dls) == 1
        assert dls[0].job_id == job.job_id
        assert dls[0].last_error == "permanent failure"

    def test_get_latest_job_for_version(self, repo: SqliteMetadataRepository):
        repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="INGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        job2 = repo.enqueue_ingest_job(
            tenant_id="t1", space_id="s1", file_version_id="fv1",
            job_type="REINGEST", dataset_id="ds1", ingest_engine="ragflow",
        )
        latest = repo.get_latest_job_for_version("fv1")
        assert latest is not None
        assert latest.job_id == job2.job_id


class TestDocumentIndex:
    def test_record_and_lookup(self, repo: SqliteMetadataRepository):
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
            dataset_id="ds1", doc_id="doc_123", file_version_id=v.file_version_id,
        )

        file_rec = repo.get_file_by_document(
            tenant_id="t1", space_id="s1", ingest_engine="ragflow",
            dataset_id="ds1", doc_id="doc_123",
        )
        assert file_rec is not None
        assert file_rec.file_id == "f1"

        # canonical_doc_id should be set on the version
        v_updated = repo.get_file_version(v.file_version_id)
        assert v_updated is not None
        assert v_updated.canonical_doc_id == "doc_123"

    def test_list_and_delete_document_ids(self, repo: SqliteMetadataRepository):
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
        assert docs[0] == ("ds1", "doc_a", "ragflow")

        deleted = repo.delete_document_index_for_file("f1")
        assert deleted == 1
        assert repo.list_document_ids_for_file("f1") == []

    def test_skip_empty_values(self, repo: SqliteMetadataRepository):
        repo.record_document_index(
            tenant_id="", space_id="s1", ingest_engine="ragflow",
            dataset_id="ds1", doc_id="d1", file_version_id="fv1",
        )
        # Should be no-op
        assert repo.list_document_ids_for_file("nonexistent") == []


class TestHealthCheck:
    def test_passes(self, repo: SqliteMetadataRepository):
        assert repo.health_check() is True


class TestPersistence:
    def test_data_survives_reopen(self, tmp_path):
        db_path = str(tmp_path / "persist.db")
        repo1 = SqliteMetadataRepository(db_path=db_path)
        repo1.create_file_record(
            tenant_id="t1", space_id="s1", file_id="f1", folder_id=None,
            original_name="a.txt", ext="txt", size_bytes=10, sha256="s1",
            storage_path="/a", created_by=None, tag_ids=["t1"], attributes={"k": "v"},
        )
        del repo1

        repo2 = SqliteMetadataRepository(db_path=db_path)
        fetched = repo2.get_file("f1")
        assert fetched is not None
        assert fetched.original_name == "a.txt"
        assert fetched.tag_ids == ["t1"]
        assert fetched.attributes == {"k": "v"}
