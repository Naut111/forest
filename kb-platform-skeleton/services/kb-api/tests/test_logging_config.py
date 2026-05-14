"""Tests for core.logging_config — structured JSON logging."""

from __future__ import annotations

import json
import logging
import os

import pytest

from app.core.logging_config import JsonFormatter, HumanFormatter, configure_logging


class TestJsonFormatter:
    def test_basic_format(self):
        formatter = JsonFormatter()
        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="test.py",
            lineno=42,
            msg="hello %s",
            args=("world",),
            exc_info=None,
        )
        output = formatter.format(record)
        parsed = json.loads(output)
        assert parsed["level"] == "INFO"
        assert parsed["logger"] == "test.logger"
        assert parsed["msg"] == "hello world"
        assert parsed["line"] == 42
        assert "ts" in parsed

    def test_exception_included(self):
        formatter = JsonFormatter()
        try:
            raise ValueError("boom")
        except ValueError:
            import sys
            exc_info = sys.exc_info()

        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=1,
            msg="error occurred",
            args=(),
            exc_info=exc_info,
        )
        output = formatter.format(record)
        parsed = json.loads(output)
        assert "exception" in parsed
        assert "ValueError" in parsed["exception"]

    def test_extra_fields_propagated(self):
        formatter = JsonFormatter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="with context",
            args=(),
            exc_info=None,
        )
        record.trace_id = "abc123"  # type: ignore[attr-defined]
        record.tenant_id = "tenant-1"  # type: ignore[attr-defined]
        output = formatter.format(record)
        parsed = json.loads(output)
        assert parsed["trace_id"] == "abc123"
        assert parsed["tenant_id"] == "tenant-1"


class TestHumanFormatter:
    def test_basic_format(self):
        formatter = HumanFormatter()
        record = logging.LogRecord(
            name="test.logger",
            level=logging.WARNING,
            pathname="test.py",
            lineno=10,
            msg="something happened",
            args=(),
            exc_info=None,
        )
        output = formatter.format(record)
        assert "WARNI" in output
        assert "test.logger" in output
        assert "something happened" in output


class TestConfigureLogging:
    def test_configure_json(self):
        os.environ["KB_LOG_FORMAT"] = "json"
        os.environ["KB_LOG_LEVEL"] = "DEBUG"
        configure_logging()
        root = logging.getLogger()
        assert root.level == logging.DEBUG
        assert any(isinstance(h.formatter, JsonFormatter) for h in root.handlers)

    def test_configure_text(self):
        os.environ["KB_LOG_FORMAT"] = "text"
        os.environ["KB_LOG_LEVEL"] = "INFO"
        configure_logging()
        root = logging.getLogger()
        assert any(isinstance(h.formatter, HumanFormatter) for h in root.handlers)
