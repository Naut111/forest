"""Tests for persistent audit logger."""

from __future__ import annotations

import os
import tempfile

from app.core.audit import AuditLogger


class TestAuditLogger:
    def _make_logger(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        return AuditLogger(db_path=path, enabled=True), path

    def test_log_and_query(self):
        logger, path = self._make_logger()
        try:
            logger.log(
                "search",
                tenant_id="t1",
                space_id="s1",
                actor="alice",
                trace_id="abc",
                resource_type="dataset",
                resource_id="ds1",
                detail={"query_len": 10, "topk": 5},
            )
            logger.log("file.upload", tenant_id="t1", resource_type="file", resource_id="f1")
            logger.log("file.delete", tenant_id="t2", resource_type="file", resource_id="f2")

            all_events = logger.query(limit=100)
            assert len(all_events) == 3

            t1_events = logger.query(tenant_id="t1")
            assert len(t1_events) == 2

            search_events = logger.query(action="search")
            assert len(search_events) == 1
            assert search_events[0]["actor"] == "alice"

            file_events = logger.query(resource_type="file")
            assert len(file_events) == 2
        finally:
            os.unlink(path)

    def test_disabled_does_nothing(self):
        logger = AuditLogger(enabled=False)
        logger.log("search", tenant_id="t1")
        assert logger.query() == []

    def test_query_by_resource_id(self):
        logger, path = self._make_logger()
        try:
            logger.log("file.upload", resource_type="file", resource_id="f42")
            logger.log("file.upload", resource_type="file", resource_id="f99")

            result = logger.query(resource_id="f42")
            assert len(result) == 1
            assert result[0]["resource_id"] == "f42"
        finally:
            os.unlink(path)

    def test_outcome_field(self):
        logger, path = self._make_logger()
        try:
            logger.log("search", outcome="error", detail={"reason": "upstream_timeout"})
            events = logger.query()
            assert events[0]["outcome"] == "error"
        finally:
            os.unlink(path)

    def test_query_limit(self):
        logger, path = self._make_logger()
        try:
            for i in range(20):
                logger.log(f"action_{i}")
            result = logger.query(limit=5)
            assert len(result) == 5
        finally:
            os.unlink(path)
