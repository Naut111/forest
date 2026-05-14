"""Tests for per-tenant resource quota management."""

from __future__ import annotations

import os
import tempfile

from app.core.quota import QuotaManager


class TestQuotaManager:
    def _make_manager(self, **kwargs):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        return QuotaManager(
            db_path=path,
            enabled=True,
            default_storage_bytes=kwargs.get("storage", 1_000_000),
            default_file_count=kwargs.get("files", 100),
            default_daily_queries=kwargs.get("queries", 1000),
        ), path

    def test_default_quota_info(self):
        mgr, path = self._make_manager()
        try:
            info = mgr.get_quota_info("tenant_1")
            assert info.tenant_id == "tenant_1"
            assert info.max_storage_bytes == 1_000_000
            assert info.max_file_count == 100
            assert info.max_daily_queries == 1000
            assert info.used_storage_bytes == 0
            assert info.used_file_count == 0
            assert info.used_daily_queries == 0
        finally:
            os.unlink(path)

    def test_record_upload_increments(self):
        mgr, path = self._make_manager()
        try:
            mgr.record_upload("t1", 5000)
            mgr.record_upload("t1", 3000)
            info = mgr.get_quota_info("t1")
            assert info.used_storage_bytes == 8000
            assert info.used_file_count == 2
        finally:
            os.unlink(path)

    def test_record_delete_decrements(self):
        mgr, path = self._make_manager()
        try:
            mgr.record_upload("t1", 5000)
            mgr.record_upload("t1", 3000)
            mgr.record_delete("t1", 5000)
            info = mgr.get_quota_info("t1")
            assert info.used_storage_bytes == 3000
            assert info.used_file_count == 1
        finally:
            os.unlink(path)

    def test_record_query_increments(self):
        mgr, path = self._make_manager()
        try:
            for _ in range(5):
                mgr.record_query("t1")
            info = mgr.get_quota_info("t1")
            assert info.used_daily_queries == 5
        finally:
            os.unlink(path)

    def test_upload_quota_check(self):
        mgr, path = self._make_manager(storage=10000, files=2)
        try:
            allowed, _ = mgr.check_upload_allowed("t1", 5000)
            assert allowed

            mgr.record_upload("t1", 5000)
            mgr.record_upload("t1", 3000)
            # file count exceeded (2/2)
            allowed, reason = mgr.check_upload_allowed("t1", 100)
            assert not allowed
            assert "file count" in reason
        finally:
            os.unlink(path)

    def test_storage_quota_check(self):
        mgr, path = self._make_manager(storage=10000, files=100)
        try:
            mgr.record_upload("t1", 8000)
            allowed, reason = mgr.check_upload_allowed("t1", 3000)
            assert not allowed
            assert "storage" in reason

            allowed, _ = mgr.check_upload_allowed("t1", 1000)
            assert allowed
        finally:
            os.unlink(path)

    def test_query_quota_check(self):
        mgr, path = self._make_manager(queries=3)
        try:
            for _ in range(3):
                mgr.record_query("t1")
            allowed, reason = mgr.check_query_allowed("t1")
            assert not allowed
            assert "query" in reason
        finally:
            os.unlink(path)

    def test_set_custom_quota(self):
        mgr, path = self._make_manager()
        try:
            info = mgr.set_tenant_quota("t1", max_file_count=5)
            assert info.max_file_count == 5
            assert info.max_storage_bytes == 1_000_000  # unchanged

            info = mgr.set_tenant_quota("t1", max_storage_bytes=500)
            assert info.max_storage_bytes == 500
            assert info.max_file_count == 5  # preserved from previous
        finally:
            os.unlink(path)

    def test_tenant_isolation(self):
        mgr, path = self._make_manager()
        try:
            mgr.record_upload("t1", 1000)
            mgr.record_upload("t2", 2000)

            info1 = mgr.get_quota_info("t1")
            info2 = mgr.get_quota_info("t2")
            assert info1.used_storage_bytes == 1000
            assert info2.used_storage_bytes == 2000
        finally:
            os.unlink(path)

    def test_disabled_always_allows(self):
        mgr = QuotaManager(enabled=False)
        allowed, _ = mgr.check_upload_allowed("t1", 999999999)
        assert allowed
        allowed, _ = mgr.check_query_allowed("t1")
        assert allowed

    def test_remaining_calculations(self):
        mgr, path = self._make_manager(storage=10000, files=5, queries=100)
        try:
            mgr.record_upload("t1", 3000)
            mgr.record_upload("t1", 2000)
            for _ in range(10):
                mgr.record_query("t1")

            info = mgr.get_quota_info("t1")
            assert info.storage_remaining == 5000
            assert info.files_remaining == 3
            assert info.queries_remaining == 90
        finally:
            os.unlink(path)

    def test_delete_does_not_go_negative(self):
        mgr, path = self._make_manager()
        try:
            mgr.record_delete("t1", 999999)
            info = mgr.get_quota_info("t1")
            assert info.used_storage_bytes == 0
            assert info.used_file_count == 0
        finally:
            os.unlink(path)
