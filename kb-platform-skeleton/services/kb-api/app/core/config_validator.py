from __future__ import annotations

"""Startup configuration validator.

Validates that critical environment variables are present and well-formed
at application startup. Fails fast with clear error messages rather than
failing silently at runtime.

Called once during FastAPI startup event.
"""

import logging
import os
import sys
from dataclasses import dataclass, field
from typing import List, Optional

LOGGER = logging.getLogger("kb.config_validator")


@dataclass
class ConfigIssue:
    level: str  # "fatal" | "warning"
    env_var: str
    message: str


@dataclass
class ValidationResult:
    issues: List[ConfigIssue] = field(default_factory=list)

    @property
    def has_fatal(self) -> bool:
        return any(i.level == "fatal" for i in self.issues)

    @property
    def fatals(self) -> List[ConfigIssue]:
        return [i for i in self.issues if i.level == "fatal"]

    @property
    def warnings(self) -> List[ConfigIssue]:
        return [i for i in self.issues if i.level == "warning"]


def _get(name: str) -> str:
    return (os.getenv(name) or "").strip()


def validate_config(*, fail_fast: Optional[bool] = None) -> ValidationResult:
    """Validate critical configuration at startup.

    Args:
        fail_fast: If True, sys.exit(1) on fatal issues. Defaults to
                   KB_CONFIG_FAIL_FAST env var (default: true in production).
    """
    if fail_fast is None:
        fail_fast = _get("KB_CONFIG_FAIL_FAST").lower() not in {"0", "false", "no", "off"}

    result = ValidationResult()

    # --- Ragflow connectivity (required for core search/ingest) ---
    ragflow_url = _get("RAGFLOW_BASE_URL")
    ragflow_token = _get("RAGFLOW_TOKEN")
    ragflow_user = _get("RAGFLOW_USER")
    ragflow_password = _get("RAGFLOW_PASSWORD")

    if not ragflow_url:
        result.issues.append(ConfigIssue(
            level="warning",
            env_var="RAGFLOW_BASE_URL",
            message="RAGFLOW_BASE_URL not set; using default http://127.0.0.1:32657",
        ))

    has_token = bool(ragflow_token)
    has_user_pass = bool(ragflow_user and ragflow_password)
    if not has_token and not has_user_pass:
        result.issues.append(ConfigIssue(
            level="fatal",
            env_var="RAGFLOW_TOKEN / RAGFLOW_USER+RAGFLOW_PASSWORD",
            message="No Ragflow credentials configured. Set RAGFLOW_TOKEN or both RAGFLOW_USER and RAGFLOW_PASSWORD.",
        ))

    # --- Auth mode consistency ---
    auth_mode = _get("KB_AUTH_MODE") or "strict"
    internal_token = _get("KB_INTERNAL_TOKEN")
    if auth_mode == "strict" and not internal_token:
        result.issues.append(ConfigIssue(
            level="fatal",
            env_var="KB_INTERNAL_TOKEN",
            message="KB_AUTH_MODE=strict but KB_INTERNAL_TOKEN is empty. "
                    "Set KB_INTERNAL_TOKEN or use KB_AUTH_MODE=off for development.",
        ))

    # --- Storage root ---
    storage_root = _get("KB_STORAGE_ROOT") or "/data/kb"
    if storage_root and not os.path.isdir(storage_root):
        result.issues.append(ConfigIssue(
            level="warning",
            env_var="KB_STORAGE_ROOT",
            message=f"KB_STORAGE_ROOT={storage_root!r} does not exist yet; uploads will create it on demand.",
        ))

    # --- Metadata backend ---
    metadata_backend = _get("KB_METADATA_BACKEND") or "sqlite"
    if metadata_backend not in {"sqlite", "memory"}:
        result.issues.append(ConfigIssue(
            level="fatal",
            env_var="KB_METADATA_BACKEND",
            message=f"Invalid KB_METADATA_BACKEND={metadata_backend!r}; must be 'sqlite' or 'memory'.",
        ))

    # --- Numeric range checks ---
    for env_name, default, min_val, max_val in [
        ("KB_MAX_CONCURRENT_SEARCHES", "0", 0, 1000),
        ("KB_SEARCH_CACHE_TTL_SEC", "3", 0, 3600),
        ("KB_SEARCH_CACHE_MAX_ITEMS", "2048", 64, 200000),
        ("KB_RATE_LIMIT_RATE", "20", 0.1, 10000),
        ("KB_RATE_LIMIT_BURST", "50", 1, 100000),
    ]:
        raw = _get(env_name) or str(default)
        try:
            val = float(raw)
            if val < min_val or val > max_val:
                result.issues.append(ConfigIssue(
                    level="warning",
                    env_var=env_name,
                    message=f"{env_name}={raw} out of expected range [{min_val}, {max_val}].",
                ))
        except ValueError:
            result.issues.append(ConfigIssue(
                level="warning",
                env_var=env_name,
                message=f"{env_name}={raw!r} is not a valid number.",
            ))

    # --- Report ---
    for w in result.warnings:
        LOGGER.warning("[config] %s: %s", w.env_var, w.message)
    for f in result.fatals:
        LOGGER.error("[config] FATAL: %s: %s", f.env_var, f.message)

    if result.has_fatal and fail_fast:
        LOGGER.error("[config] Startup aborted due to %d fatal config issue(s)", len(result.fatals))
        sys.exit(1)

    if not result.issues:
        LOGGER.info("[config] all startup checks passed")

    return result
