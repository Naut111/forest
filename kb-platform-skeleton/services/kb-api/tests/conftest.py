"""Shared test fixtures and configuration."""

from __future__ import annotations

import os
import sys

# Ensure the app package is importable when running tests from the tests/ directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Disable auth by default for tests
os.environ.setdefault("KB_AUTH_MODE", "off")
os.environ.setdefault("KB_METADATA_BACKEND", "memory")
os.environ.setdefault("KB_SEARCH_CACHE_ENABLED", "false")
os.environ.setdefault("KB_ENABLE_INGEST_WORKER", "false")
os.environ.setdefault("KB_ENABLE_LOCAL_MCP_SERVER", "false")
os.environ.setdefault("KB_RATE_LIMIT_ENABLED", "false")
os.environ.setdefault("KB_AUDIT_ENABLED", "false")
os.environ.setdefault("KB_CONFIG_FAIL_FAST", "false")
os.environ.setdefault("KB_DOC_ACL_ENABLED", "false")
os.environ.setdefault("KB_FEEDBACK_ENABLED", "false")
os.environ.setdefault("KB_GROUNDING_ENABLED", "false")
