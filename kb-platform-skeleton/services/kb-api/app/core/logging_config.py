from __future__ import annotations

"""Structured JSON logging configuration.

Replaces plain-text stdout logging with JSON-formatted log lines that are
parsable by ELK/Loki/CloudWatch/Datadog. Falls back to human-readable
format when KB_LOG_FORMAT=text (useful for local development).
"""

import json
import logging
import os
import sys
import traceback
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    """Emit each log record as a single-line JSON object."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "ts": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "module": record.module,
            "func": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info and record.exc_info[1] is not None:
            log_entry["exception"] = self.formatException(record.exc_info)

        # Propagate extra fields (e.g. trace_id, tenant_id from request context)
        for key in ("trace_id", "span_id", "tenant_id", "request_id", "domain",
                     "agent_id", "run_id", "kb_namespace", "file_id", "job_id"):
            val = getattr(record, key, None)
            if val:
                log_entry[key] = val

        return json.dumps(log_entry, ensure_ascii=False, default=str)


class HumanFormatter(logging.Formatter):
    """Concise human-readable format for local development."""

    def __init__(self) -> None:
        super().__init__(
            fmt="%(asctime)s %(levelname)-5s [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )


def configure_logging() -> None:
    """Set up root logger with structured JSON or human-readable format.

    Environment variables:
    - KB_LOG_LEVEL: DEBUG / INFO / WARNING / ERROR (default: INFO)
    - KB_LOG_FORMAT: json / text (default: json)
    """
    level_name = (os.getenv("KB_LOG_LEVEL", "info") or "info").upper()
    level = getattr(logging, level_name, logging.INFO)

    log_format = (os.getenv("KB_LOG_FORMAT", "json") or "json").strip().lower()

    root = logging.getLogger()
    root.setLevel(level)

    # Remove existing handlers to avoid duplicates
    for h in root.handlers[:]:
        root.removeHandler(h)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    if log_format == "text":
        handler.setFormatter(HumanFormatter())
    else:
        handler.setFormatter(JsonFormatter())

    root.addHandler(handler)

    # Suppress noisy third-party loggers
    for name in ("urllib3", "httpcore", "httpx", "uvicorn.access"):
        logging.getLogger(name).setLevel(max(level, logging.WARNING))
