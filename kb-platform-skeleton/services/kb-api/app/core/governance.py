from __future__ import annotations

"""Data governance — lifecycle management, retention, compliance.

Provides:
- Retention policies: auto-expire/archive data past retention period
- Lifecycle transitions: draft → active → archived → purged
- Compliance hooks: deletion audit trail, PII detection, export controls
- Soft-delete with configurable retention window before hard purge

Environment variables:
- KB_GOVERNANCE_ENABLED: true/false (default: false)
- KB_GOVERNANCE_RETENTION_DAYS: default retention for deleted items (default: 30)
- KB_GOVERNANCE_AUTO_PURGE: auto-purge expired items (default: false)
- KB_GOVERNANCE_PII_SCAN: enable PII pattern scanning on upload (default: false)
"""

import json
import logging
import os
import re
import sqlite3
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

LOGGER = logging.getLogger("kb.governance")

_PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "phone_cn": re.compile(r"1[3-9]\d{9}"),
    "id_card_cn": re.compile(r"\d{17}[\dXx]"),
    "credit_card": re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"),
}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS governance_policies (
    policy_id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL DEFAULT '*',
    namespace TEXT NOT NULL DEFAULT '*',
    retention_days INTEGER NOT NULL DEFAULT 30,
    auto_purge INTEGER NOT NULL DEFAULT 0,
    pii_scan INTEGER NOT NULL DEFAULT 0,
    allowed_extensions_json TEXT NOT NULL DEFAULT '[]',
    max_file_size_bytes INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_gov_policy_tenant ON governance_policies(tenant_id);

CREATE TABLE IF NOT EXISTS governance_events (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    tenant_id TEXT NOT NULL DEFAULT '',
    resource_type TEXT NOT NULL DEFAULT '',
    resource_id TEXT NOT NULL DEFAULT '',
    actor TEXT NOT NULL DEFAULT '',
    detail_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_gov_events_ts ON governance_events(created_at);
CREATE INDEX IF NOT EXISTS idx_gov_events_type ON governance_events(event_type, created_at);

CREATE TABLE IF NOT EXISTS deletion_audit (
    audit_id TEXT PRIMARY KEY,
    file_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL,
    original_name TEXT NOT NULL DEFAULT '',
    sha256 TEXT NOT NULL DEFAULT '',
    deleted_by TEXT NOT NULL DEFAULT '',
    deletion_type TEXT NOT NULL DEFAULT 'soft',
    retention_until TEXT,
    purged_at TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_del_audit_file ON deletion_audit(file_id);
CREATE INDEX IF NOT EXISTS idx_del_audit_retention ON deletion_audit(retention_until);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class RetentionPolicy:
    policy_id: str
    tenant_id: str
    namespace: str
    retention_days: int
    auto_purge: bool
    pii_scan: bool
    allowed_extensions: List[str]
    max_file_size_bytes: int


@dataclass
class PIIScanResult:
    has_pii: bool
    findings: List[Dict[str, Any]] = field(default_factory=list)
    total_matches: int = 0


@dataclass
class PurgeCandidate:
    audit_id: str
    file_id: str
    tenant_id: str
    original_name: str
    retention_until: str


class GovernanceManager:
    """Data governance with retention, compliance, and lifecycle management."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_GOVERNANCE_ENABLED", "false") or "false").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_GOVERNANCE_DB_PATH", "./data/kb_governance.db")
        self._default_retention = int(os.getenv("KB_GOVERNANCE_RETENTION_DAYS", "30") or "30")
        self._auto_purge = (os.getenv("KB_GOVERNANCE_AUTO_PURGE", "false") or "false").strip().lower() in {
            "1", "true", "yes",
        }
        self._pii_scan = (os.getenv("KB_GOVERNANCE_PII_SCAN", "false") or "false").strip().lower() in {
            "1", "true", "yes",
        }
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

    def set_retention_policy(
        self, *, tenant_id: str = "*", namespace: str = "*",
        retention_days: int = 30, auto_purge: bool = False,
        pii_scan: bool = False, allowed_extensions: Optional[List[str]] = None,
        max_file_size_bytes: int = 0,
    ) -> RetentionPolicy:
        pid = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "DELETE FROM governance_policies WHERE tenant_id=? AND namespace=?",
                    (tenant_id, namespace),
                )
                conn.execute(
                    """INSERT INTO governance_policies
                       (policy_id, tenant_id, namespace, retention_days, auto_purge,
                        pii_scan, allowed_extensions_json, max_file_size_bytes,
                        created_at, updated_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (pid, tenant_id, namespace, retention_days, int(auto_purge),
                     int(pii_scan), json.dumps(allowed_extensions or []),
                     max_file_size_bytes, now, now),
                )
                conn.commit()
            finally:
                conn.close()
        return RetentionPolicy(
            policy_id=pid, tenant_id=tenant_id, namespace=namespace,
            retention_days=retention_days, auto_purge=auto_purge,
            pii_scan=pii_scan, allowed_extensions=allowed_extensions or [],
            max_file_size_bytes=max_file_size_bytes,
        )

    def get_policy(self, tenant_id: str, namespace: str = "*") -> RetentionPolicy:
        """Get the most specific matching policy (tenant+namespace > tenant+* > *+*)."""
        conn = self._connect()
        try:
            for t, n in [(tenant_id, namespace), (tenant_id, "*"), ("*", "*")]:
                row = conn.execute(
                    "SELECT * FROM governance_policies WHERE tenant_id=? AND namespace=?",
                    (t, n),
                ).fetchone()
                if row:
                    return RetentionPolicy(
                        policy_id=row["policy_id"],
                        tenant_id=row["tenant_id"],
                        namespace=row["namespace"],
                        retention_days=row["retention_days"],
                        auto_purge=bool(row["auto_purge"]),
                        pii_scan=bool(row["pii_scan"]),
                        allowed_extensions=json.loads(row["allowed_extensions_json"] or "[]"),
                        max_file_size_bytes=row["max_file_size_bytes"],
                    )
        finally:
            conn.close()

        return RetentionPolicy(
            policy_id="", tenant_id="*", namespace="*",
            retention_days=self._default_retention, auto_purge=self._auto_purge,
            pii_scan=self._pii_scan, allowed_extensions=[], max_file_size_bytes=0,
        )

    def check_upload_compliance(
        self, *, tenant_id: str, namespace: str, file_name: str,
        file_size_bytes: int, content_sample: str = "",
    ) -> Tuple[bool, List[str]]:
        """Pre-upload compliance check. Returns (allowed, violations)."""
        if not self.enabled:
            return True, []

        policy = self.get_policy(tenant_id, namespace)
        violations: List[str] = []

        if policy.allowed_extensions:
            ext = Path(file_name).suffix.lower().lstrip(".")
            if ext not in policy.allowed_extensions:
                violations.append(f"extension '.{ext}' not in allowed list: {policy.allowed_extensions}")

        if policy.max_file_size_bytes > 0 and file_size_bytes > policy.max_file_size_bytes:
            violations.append(
                f"file size {file_size_bytes} exceeds limit {policy.max_file_size_bytes}"
            )

        if policy.pii_scan and content_sample:
            scan = self.scan_pii(content_sample)
            if scan.has_pii:
                types = [f["type"] for f in scan.findings]
                violations.append(f"PII detected: {', '.join(set(types))}")

        return len(violations) == 0, violations

    def scan_pii(self, text: str, max_matches: int = 50) -> PIIScanResult:
        """Scan text for PII patterns."""
        findings: List[Dict[str, Any]] = []
        total = 0
        for pii_type, pattern in _PII_PATTERNS.items():
            matches = pattern.findall(text)
            if matches:
                total += len(matches)
                for m in matches[:max_matches]:
                    masked = m[:3] + "***" + m[-2:] if len(m) > 5 else "***"
                    findings.append({"type": pii_type, "masked": masked})
                    if len(findings) >= max_matches:
                        break
            if len(findings) >= max_matches:
                break

        return PIIScanResult(has_pii=len(findings) > 0, findings=findings, total_matches=total)

    def record_deletion(
        self, *, file_id: str, tenant_id: str, original_name: str = "",
        sha256: str = "", deleted_by: str = "", deletion_type: str = "soft",
    ) -> str:
        """Record a file deletion for compliance audit trail."""
        if not self.enabled:
            return ""

        policy = self.get_policy(tenant_id)
        retention_until = (
            datetime.now(timezone.utc) + timedelta(days=policy.retention_days)
        ).isoformat()

        audit_id = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO deletion_audit
                       (audit_id, file_id, tenant_id, original_name, sha256,
                        deleted_by, deletion_type, retention_until, purged_at, created_at)
                       VALUES (?,?,?,?,?,?,?,?,NULL,?)""",
                    (audit_id, file_id, tenant_id, original_name, sha256,
                     deleted_by, deletion_type, retention_until, now),
                )
                conn.commit()
            finally:
                conn.close()

        return audit_id

    def find_purgeable(self) -> List[PurgeCandidate]:
        """Find soft-deleted items past their retention window."""
        if not self.enabled:
            return []

        now = _now_iso()
        conn = self._connect()
        try:
            rows = conn.execute(
                """SELECT * FROM deletion_audit
                   WHERE purged_at IS NULL AND retention_until <= ?
                   ORDER BY retention_until LIMIT 500""",
                (now,),
            ).fetchall()
            return [
                PurgeCandidate(
                    audit_id=r["audit_id"],
                    file_id=r["file_id"],
                    tenant_id=r["tenant_id"],
                    original_name=r["original_name"],
                    retention_until=r["retention_until"],
                )
                for r in rows
            ]
        finally:
            conn.close()

    def mark_purged(self, audit_id: str) -> None:
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    "UPDATE deletion_audit SET purged_at=? WHERE audit_id=?",
                    (now, audit_id),
                )
                conn.commit()
            finally:
                conn.close()

    def log_event(
        self, *, event_type: str, tenant_id: str = "", resource_type: str = "",
        resource_id: str = "", actor: str = "", detail: Optional[Dict[str, Any]] = None,
    ) -> None:
        if not self.enabled:
            return
        eid = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO governance_events
                       (event_id, event_type, tenant_id, resource_type, resource_id,
                        actor, detail_json, created_at)
                       VALUES (?,?,?,?,?,?,?,?)""",
                    (eid, event_type, tenant_id, resource_type, resource_id,
                     actor, json.dumps(detail or {}, ensure_ascii=False), now),
                )
                conn.commit()
            finally:
                conn.close()

    def get_deletion_history(self, tenant_id: str = "", limit: int = 100) -> List[Dict[str, Any]]:
        conn = self._connect()
        try:
            if tenant_id:
                rows = conn.execute(
                    "SELECT * FROM deletion_audit WHERE tenant_id=? ORDER BY created_at DESC LIMIT ?",
                    (tenant_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM deletion_audit ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()


_gov_mgr: Optional[GovernanceManager] = None
_gov_lock = threading.Lock()


def get_governance_manager() -> GovernanceManager:
    global _gov_mgr
    if _gov_mgr is not None:
        return _gov_mgr
    with _gov_lock:
        if _gov_mgr is None:
            _gov_mgr = GovernanceManager()
    return _gov_mgr
