"""Tests for startup configuration validator."""

from __future__ import annotations

import os
from unittest.mock import patch

from app.core.config_validator import validate_config


class TestConfigValidator:
    def test_all_good(self):
        env = {
            "RAGFLOW_TOKEN": "test-token",
            "KB_AUTH_MODE": "off",
            "KB_METADATA_BACKEND": "sqlite",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        assert not result.has_fatal

    def test_missing_ragflow_credentials(self):
        env = {
            "RAGFLOW_TOKEN": "",
            "RAGFLOW_USER": "",
            "RAGFLOW_PASSWORD": "",
            "KB_AUTH_MODE": "off",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        fatals = [i for i in result.fatals if "Ragflow" in i.message]
        assert len(fatals) == 1

    def test_user_pass_auth_is_valid(self):
        env = {
            "RAGFLOW_TOKEN": "",
            "RAGFLOW_USER": "admin",
            "RAGFLOW_PASSWORD": "secret",
            "KB_AUTH_MODE": "off",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        ragflow_fatals = [i for i in result.fatals if "Ragflow" in i.message]
        assert len(ragflow_fatals) == 0

    def test_strict_auth_without_token(self):
        env = {
            "RAGFLOW_TOKEN": "tok",
            "KB_AUTH_MODE": "strict",
            "KB_INTERNAL_TOKEN": "",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        auth_fatals = [i for i in result.fatals if "KB_INTERNAL_TOKEN" in i.env_var]
        assert len(auth_fatals) == 1

    def test_strict_auth_with_token(self):
        env = {
            "RAGFLOW_TOKEN": "tok",
            "KB_AUTH_MODE": "strict",
            "KB_INTERNAL_TOKEN": "my-secret",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        auth_fatals = [i for i in result.fatals if "KB_INTERNAL_TOKEN" in i.env_var]
        assert len(auth_fatals) == 0

    def test_invalid_metadata_backend(self):
        env = {
            "RAGFLOW_TOKEN": "tok",
            "KB_AUTH_MODE": "off",
            "KB_METADATA_BACKEND": "postgres",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        backend_fatals = [i for i in result.fatals if "KB_METADATA_BACKEND" in i.env_var]
        assert len(backend_fatals) == 1

    def test_numeric_out_of_range_warning(self):
        env = {
            "RAGFLOW_TOKEN": "tok",
            "KB_AUTH_MODE": "off",
            "KB_SEARCH_CACHE_TTL_SEC": "99999",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        ttl_warnings = [i for i in result.warnings if "KB_SEARCH_CACHE_TTL_SEC" in i.env_var]
        assert len(ttl_warnings) == 1

    def test_numeric_non_number_warning(self):
        env = {
            "RAGFLOW_TOKEN": "tok",
            "KB_AUTH_MODE": "off",
            "KB_RATE_LIMIT_RATE": "not_a_number",
        }
        with patch.dict(os.environ, env, clear=False):
            result = validate_config(fail_fast=False)
        rate_warnings = [i for i in result.warnings if "KB_RATE_LIMIT_RATE" in i.env_var]
        assert len(rate_warnings) == 1
