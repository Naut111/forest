from __future__ import annotations

"""Document-level ACL — row-level security on search results.

Filters search results based on per-document access controls stored
in document metadata attributes. Supports:
- security_level: public|internal|confidential|restricted
- acl_roles: comma-separated roles (e.g. "admin,analyst,auditor")
- acl_users: comma-separated user IDs

When enabled, documents are filtered post-retrieval based on the requesting
user's role and identity from the request context.

Environment variables:
- KB_DOC_ACL_ENABLED: true/false (default: false)
- KB_DOC_ACL_DEFAULT_LEVEL: default security level (default: public)
- KB_DOC_ACL_LEVEL_ORDER: comma-separated level order, lowest to highest
  (default: public,internal,confidential,restricted)
"""

import logging
import os
from typing import Any, Dict, List, Optional, Set

LOGGER = logging.getLogger("kb.document_acl")

_DEFAULT_LEVELS = ["public", "internal", "confidential", "restricted"]


def _is_enabled() -> bool:
    return (os.getenv("KB_DOC_ACL_ENABLED", "false") or "false").strip().lower() in {
        "1", "true", "yes", "on",
    }


def _level_order() -> List[str]:
    raw = (os.getenv("KB_DOC_ACL_LEVEL_ORDER", "") or "").strip()
    if raw:
        return [s.strip().lower() for s in raw.split(",") if s.strip()]
    return list(_DEFAULT_LEVELS)


def _default_level() -> str:
    return (os.getenv("KB_DOC_ACL_DEFAULT_LEVEL", "public") or "public").strip().lower()


def _get_user_max_level(actor: str, roles: Set[str]) -> str:
    """Determine the max security level accessible to the user.

    Default policy: any authenticated user can access 'internal'.
    Users with 'admin' or 'auditor' role can access all levels.
    Override by setting KB_DOC_ACL_ROLE_MAP (future).
    """
    if not actor:
        return "public"

    privileged_roles = {"admin", "auditor", "security_officer", "compliance"}
    if roles & privileged_roles:
        return "restricted"

    elevated_roles = {"analyst", "manager", "editor"}
    if roles & elevated_roles:
        return "confidential"

    return "internal"


def filter_by_document_acl(
    items: List[Dict[str, Any]],
    *,
    actor: str = "",
    user_roles: Optional[Set[str]] = None,
    user_id: str = "",
) -> List[Dict[str, Any]]:
    """Filter search result items based on document-level ACL.

    Each item's payload.attributes may contain:
    - security_level: public|internal|confidential|restricted
    - acl_roles: comma-separated allowed roles
    - acl_users: comma-separated allowed user IDs

    Rules:
    1. If security_level is set, user's max level must be >= doc level
    2. If acl_roles is set, user must have at least one matching role
    3. If acl_users is set, user_id must be in the list
    4. If doc has no ACL metadata, use default level (public)
    """
    if not _is_enabled():
        return items

    levels = _level_order()
    roles = user_roles or set()
    user_max_level = _get_user_max_level(actor, roles)
    user_level_idx = levels.index(user_max_level) if user_max_level in levels else 0
    default_level = _default_level()

    filtered: List[Dict[str, Any]] = []
    for item in items:
        attrs = _extract_attributes(item)
        if not _check_level(attrs, levels, user_level_idx, default_level):
            continue
        if not _check_roles(attrs, roles):
            continue
        if not _check_users(attrs, user_id):
            continue
        filtered.append(item)

    removed = len(items) - len(filtered)
    if removed > 0:
        LOGGER.info(
            "document ACL filtered %d/%d items (actor=%s, level=%s, roles=%s)",
            removed, len(items), actor or "-", user_max_level, ",".join(sorted(roles)) or "-",
        )

    return filtered


def _extract_attributes(item: Dict[str, Any]) -> Dict[str, str]:
    """Extract attributes from a search item dict."""
    payload = item.get("payload")
    if not isinstance(payload, dict):
        return {}
    for key in ("attributes", "metadata", "meta"):
        val = payload.get(key)
        if isinstance(val, dict):
            return {str(k): str(v) for k, v in val.items() if v is not None}
    return {}


def _check_level(
    attrs: Dict[str, str],
    levels: List[str],
    user_level_idx: int,
    default_level: str,
) -> bool:
    """Check if user's level is sufficient for the document's security level."""
    doc_level = attrs.get("security_level", default_level).strip().lower()
    if doc_level not in levels:
        return True  # unknown level → permissive
    doc_level_idx = levels.index(doc_level)
    return user_level_idx >= doc_level_idx


def _check_roles(attrs: Dict[str, str], user_roles: Set[str]) -> bool:
    """Check if user has a required role (if document specifies acl_roles)."""
    acl_roles_raw = attrs.get("acl_roles", "").strip()
    if not acl_roles_raw:
        return True  # no role restriction
    required = {r.strip().lower() for r in acl_roles_raw.split(",") if r.strip()}
    if not required:
        return True
    return bool(user_roles & required)


def _check_users(attrs: Dict[str, str], user_id: str) -> bool:
    """Check if user_id is in the allowed users list (if specified)."""
    acl_users_raw = attrs.get("acl_users", "").strip()
    if not acl_users_raw:
        return True  # no user restriction
    allowed = {u.strip() for u in acl_users_raw.split(",") if u.strip()}
    if not allowed:
        return True
    return user_id in allowed
