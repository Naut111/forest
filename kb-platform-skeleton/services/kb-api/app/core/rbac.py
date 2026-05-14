from __future__ import annotations

"""Fine-grained RBAC — Role-Based Access Control.

Provides pre-retrieval and pre-action access control based on:
- Tenant isolation (tenant_id boundary)
- Project/space-level roles
- Security level clearance
- Per-action permissions

Roles hierarchy (lowest to highest):
  viewer → editor → manager → admin → super_admin

Environment variables:
- KB_RBAC_ENABLED: true/false (default: false)
- KB_RBAC_DB_PATH: SQLite path (default: ./data/kb_rbac.db)
- KB_RBAC_DEFAULT_ROLE: default role for new users (default: viewer)
"""

import json
import logging
import os
import sqlite3
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

LOGGER = logging.getLogger("kb.rbac")

ROLE_HIERARCHY = ["viewer", "editor", "manager", "admin", "super_admin"]

PERMISSIONS: Dict[str, Set[str]] = {
    "viewer": {"search", "view_file", "view_version", "submit_feedback"},
    "editor": {"search", "view_file", "view_version", "submit_feedback",
               "upload_file", "set_attributes", "reingest"},
    "manager": {"search", "view_file", "view_version", "submit_feedback",
                "upload_file", "set_attributes", "reingest",
                "delete_file", "batch_delete", "batch_reingest",
                "rollback_version", "manage_batch"},
    "admin": {"search", "view_file", "view_version", "submit_feedback",
              "upload_file", "set_attributes", "reingest",
              "delete_file", "batch_delete", "batch_reingest",
              "rollback_version", "manage_batch",
              "manage_users", "manage_roles", "manage_quotas",
              "view_audit", "manage_governance"},
    "super_admin": {"*"},
}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS rbac_assignments (
    assignment_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    space_id TEXT NOT NULL DEFAULT '*',
    role TEXT NOT NULL,
    granted_by TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    expires_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_rbac_user_scope
    ON rbac_assignments(user_id, tenant_id, space_id);
CREATE INDEX IF NOT EXISTS idx_rbac_tenant ON rbac_assignments(tenant_id);

CREATE TABLE IF NOT EXISTS rbac_api_keys (
    key_id TEXT PRIMARY KEY,
    key_hash TEXT NOT NULL UNIQUE,
    user_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    name TEXT NOT NULL DEFAULT '',
    scopes_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    expires_at TEXT,
    is_revoked INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_apikey_hash ON rbac_api_keys(key_hash);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class RoleAssignment:
    assignment_id: str
    user_id: str
    tenant_id: str
    space_id: str
    role: str
    granted_by: str
    created_at: str
    expires_at: Optional[str] = None


@dataclass
class AccessDecision:
    allowed: bool
    reason: str
    role: str = ""
    permissions: Set[str] = field(default_factory=set)


class RBACManager:
    """Fine-grained RBAC with tenant/space scoping."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_RBAC_ENABLED", "false") or "false").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_RBAC_DB_PATH", "./data/kb_rbac.db")
        self._default_role = os.getenv("KB_RBAC_DEFAULT_ROLE", "viewer") or "viewer"
        self._lock = threading.Lock()
        if self.enabled:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=5)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(_SCHEMA)
            conn.commit()
        finally:
            conn.close()

    def assign_role(
        self, *, user_id: str, tenant_id: str, space_id: str = "*",
        role: str, granted_by: str = "", expires_at: Optional[str] = None,
    ) -> RoleAssignment:
        """Assign a role to a user within a tenant/space scope."""
        if role not in ROLE_HIERARCHY:
            raise ValueError(f"invalid role: {role}")

        aid = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT OR REPLACE INTO rbac_assignments
                       (assignment_id, user_id, tenant_id, space_id, role, granted_by, created_at, expires_at)
                       VALUES (?,?,?,?,?,?,?,?)""",
                    (aid, user_id, tenant_id, space_id, role, granted_by, now, expires_at),
                )
                conn.commit()
            finally:
                conn.close()

        LOGGER.info("rbac: assigned role=%s to user=%s tenant=%s space=%s", role, user_id, tenant_id, space_id)
        return RoleAssignment(
            assignment_id=aid, user_id=user_id, tenant_id=tenant_id,
            space_id=space_id, role=role, granted_by=granted_by,
            created_at=now, expires_at=expires_at,
        )

    def revoke_role(self, user_id: str, tenant_id: str, space_id: str = "*") -> bool:
        with self._lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "DELETE FROM rbac_assignments WHERE user_id=? AND tenant_id=? AND space_id=?",
                    (user_id, tenant_id, space_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def get_effective_role(self, user_id: str, tenant_id: str, space_id: str = "*") -> str:
        """Get the highest effective role for a user in a given scope."""
        if not self.enabled:
            return "admin"

        conn = self._connect()
        try:
            now = _now_iso()
            rows = conn.execute(
                """SELECT role FROM rbac_assignments
                   WHERE user_id=? AND tenant_id=?
                     AND (space_id=? OR space_id='*')
                     AND (expires_at IS NULL OR expires_at > ?)""",
                (user_id, tenant_id, space_id, now),
            ).fetchall()

            if not rows:
                return self._default_role

            best_idx = -1
            for r in rows:
                role = r["role"]
                if role in ROLE_HIERARCHY:
                    idx = ROLE_HIERARCHY.index(role)
                    best_idx = max(best_idx, idx)
            return ROLE_HIERARCHY[best_idx] if best_idx >= 0 else self._default_role
        finally:
            conn.close()

    def get_permissions(self, role: str) -> Set[str]:
        """Get all permissions for a given role."""
        if role == "super_admin":
            all_perms: Set[str] = set()
            for perms in PERMISSIONS.values():
                if "*" not in perms:
                    all_perms.update(perms)
            all_perms.add("*")
            return all_perms
        return set(PERMISSIONS.get(role, set()))

    def check_permission(
        self, *, user_id: str, tenant_id: str, space_id: str = "*",
        action: str,
    ) -> AccessDecision:
        """Check if a user has permission to perform an action."""
        if not self.enabled:
            return AccessDecision(allowed=True, reason="rbac disabled", role="admin")

        role = self.get_effective_role(user_id, tenant_id, space_id)
        perms = self.get_permissions(role)

        if "*" in perms or action in perms:
            return AccessDecision(allowed=True, reason="permitted", role=role, permissions=perms)

        return AccessDecision(
            allowed=False,
            reason=f"role '{role}' lacks permission '{action}'",
            role=role,
            permissions=perms,
        )

    def list_user_roles(self, user_id: str, tenant_id: str = "") -> List[RoleAssignment]:
        conn = self._connect()
        try:
            if tenant_id:
                rows = conn.execute(
                    "SELECT * FROM rbac_assignments WHERE user_id=? AND tenant_id=?",
                    (user_id, tenant_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM rbac_assignments WHERE user_id=?", (user_id,),
                ).fetchall()
            return [
                RoleAssignment(
                    assignment_id=r["assignment_id"],
                    user_id=r["user_id"],
                    tenant_id=r["tenant_id"],
                    space_id=r["space_id"],
                    role=r["role"],
                    granted_by=r["granted_by"],
                    created_at=r["created_at"],
                    expires_at=r["expires_at"],
                )
                for r in rows
            ]
        finally:
            conn.close()

    def list_tenant_users(self, tenant_id: str) -> List[RoleAssignment]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM rbac_assignments WHERE tenant_id=? ORDER BY user_id",
                (tenant_id,),
            ).fetchall()
            return [
                RoleAssignment(
                    assignment_id=r["assignment_id"],
                    user_id=r["user_id"],
                    tenant_id=r["tenant_id"],
                    space_id=r["space_id"],
                    role=r["role"],
                    granted_by=r["granted_by"],
                    created_at=r["created_at"],
                    expires_at=r["expires_at"],
                )
                for r in rows
            ]
        finally:
            conn.close()


_manager: Optional[RBACManager] = None
_mgr_lock = threading.Lock()


def get_rbac_manager() -> RBACManager:
    global _manager
    if _manager is not None:
        return _manager
    with _mgr_lock:
        if _manager is None:
            _manager = RBACManager()
    return _manager
