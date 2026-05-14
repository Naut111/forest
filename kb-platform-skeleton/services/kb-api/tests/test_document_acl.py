"""Tests for document-level ACL module."""

import os
import pytest

os.environ.setdefault("KB_DOC_ACL_ENABLED", "true")

from app.core.document_acl import (
    filter_by_document_acl,
    _check_level,
    _check_roles,
    _check_users,
    _get_user_max_level,
    _DEFAULT_LEVELS,
)


class TestGetUserMaxLevel:
    def test_anonymous(self):
        assert _get_user_max_level("", set()) == "public"

    def test_normal_user(self):
        assert _get_user_max_level("user1", set()) == "internal"

    def test_analyst(self):
        assert _get_user_max_level("user1", {"analyst"}) == "confidential"

    def test_admin(self):
        assert _get_user_max_level("user1", {"admin"}) == "restricted"


class TestCheckLevel:
    def test_public_accessible_by_all(self):
        assert _check_level({"security_level": "public"}, _DEFAULT_LEVELS, 0, "public")

    def test_internal_blocked_for_public(self):
        assert not _check_level({"security_level": "internal"}, _DEFAULT_LEVELS, 0, "public")

    def test_internal_accessible_by_internal(self):
        assert _check_level({"security_level": "internal"}, _DEFAULT_LEVELS, 1, "public")

    def test_restricted_needs_admin(self):
        assert _check_level({"security_level": "restricted"}, _DEFAULT_LEVELS, 3, "public")
        assert not _check_level({"security_level": "restricted"}, _DEFAULT_LEVELS, 2, "public")

    def test_unknown_level_permissive(self):
        assert _check_level({"security_level": "top_secret"}, _DEFAULT_LEVELS, 0, "public")

    def test_missing_level_uses_default(self):
        assert _check_level({}, _DEFAULT_LEVELS, 0, "public")


class TestCheckRoles:
    def test_no_restriction(self):
        assert _check_roles({}, set())

    def test_matching_role(self):
        assert _check_roles({"acl_roles": "admin,analyst"}, {"analyst"})

    def test_no_matching_role(self):
        assert not _check_roles({"acl_roles": "admin,auditor"}, {"viewer"})

    def test_empty_roles_string(self):
        assert _check_roles({"acl_roles": ""}, set())


class TestCheckUsers:
    def test_no_restriction(self):
        assert _check_users({}, "user1")

    def test_matching_user(self):
        assert _check_users({"acl_users": "user1,user2"}, "user1")

    def test_no_matching_user(self):
        assert not _check_users({"acl_users": "user1,user2"}, "user3")


class TestFilterByDocumentACL:
    def _make_item(self, doc_id, level=None, roles=None, users=None):
        attrs = {}
        if level:
            attrs["security_level"] = level
        if roles:
            attrs["acl_roles"] = roles
        if users:
            attrs["acl_users"] = users
        return {
            "doc_id": doc_id,
            "chunk_id": "c1",
            "payload": {"attributes": attrs} if attrs else {},
        }

    def test_disabled(self, monkeypatch):
        monkeypatch.setenv("KB_DOC_ACL_ENABLED", "false")
        items = [self._make_item("d1", level="restricted")]
        result = filter_by_document_acl(items, actor="", user_roles=set())
        assert len(result) == 1

    def test_level_filtering(self, monkeypatch):
        monkeypatch.setenv("KB_DOC_ACL_ENABLED", "true")
        items = [
            self._make_item("d1", level="public"),
            self._make_item("d2", level="confidential"),
            self._make_item("d3", level="restricted"),
        ]
        result = filter_by_document_acl(items, actor="user1", user_roles={"analyst"})
        doc_ids = [it["doc_id"] for it in result]
        assert "d1" in doc_ids
        assert "d2" in doc_ids
        assert "d3" not in doc_ids  # analyst can't access restricted

    def test_role_filtering(self, monkeypatch):
        monkeypatch.setenv("KB_DOC_ACL_ENABLED", "true")
        items = [
            self._make_item("d1", roles="admin"),
            self._make_item("d2"),
        ]
        result = filter_by_document_acl(items, actor="user1", user_roles={"viewer"})
        doc_ids = [it["doc_id"] for it in result]
        assert "d1" not in doc_ids
        assert "d2" in doc_ids

    def test_user_filtering(self, monkeypatch):
        monkeypatch.setenv("KB_DOC_ACL_ENABLED", "true")
        items = [
            self._make_item("d1", users="alice,bob"),
            self._make_item("d2"),
        ]
        result = filter_by_document_acl(items, actor="charlie", user_id="charlie")
        doc_ids = [it["doc_id"] for it in result]
        assert "d1" not in doc_ids
        assert "d2" in doc_ids

    def test_admin_sees_all(self, monkeypatch):
        monkeypatch.setenv("KB_DOC_ACL_ENABLED", "true")
        items = [
            self._make_item("d1", level="restricted"),
            self._make_item("d2", level="confidential"),
            self._make_item("d3", level="public"),
        ]
        result = filter_by_document_acl(items, actor="admin_user", user_roles={"admin"})
        assert len(result) == 3
