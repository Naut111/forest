from __future__ import annotations

"""Incremental indexing & version control.

Provides:
- SHA256-based change detection to skip redundant re-indexing
- Version rollback (restore a previous version as the active one)
- Version comparison (diff metadata between two versions)
- Incremental re-index: only create a new ingest job when content actually changed

Environment variables:
- KB_VERSIONING_SKIP_UNCHANGED: skip re-index when SHA256 matches latest (default: true)
- KB_VERSIONING_MAX_VERSIONS: max versions to keep per file (default: 50, 0=unlimited)
- KB_VERSIONING_RETENTION_DAYS: days to retain superseded versions (default: 90, 0=forever)
"""

import logging
import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

LOGGER = logging.getLogger("kb.versioning")


@dataclass
class VersionDiff:
    """Difference between two file versions."""
    file_id: str
    from_version: int
    to_version: int
    sha256_changed: bool
    size_changed: bool
    metadata_changes: Dict[str, Tuple[Any, Any]]
    from_version_id: str
    to_version_id: str


@dataclass
class RollbackResult:
    """Result of a version rollback operation."""
    file_id: str
    rolled_back_from: int
    rolled_back_to: int
    new_version: int
    new_file_version_id: str
    job_id: str
    needs_reindex: bool


@dataclass
class RetentionAction:
    """A version targeted for retention cleanup."""
    file_version_id: str
    file_id: str
    version: int
    lifecycle_status: str
    reason: str


def _skip_unchanged() -> bool:
    return (os.getenv("KB_VERSIONING_SKIP_UNCHANGED", "true") or "true").strip().lower() in {
        "1", "true", "yes", "on",
    }


def _max_versions() -> int:
    return int(os.getenv("KB_VERSIONING_MAX_VERSIONS", "50") or "50")


def _retention_days() -> int:
    return int(os.getenv("KB_VERSIONING_RETENTION_DAYS", "90") or "90")


def should_skip_reindex(repo: Any, file_id: str, new_sha256: str) -> bool:
    """Check if re-indexing can be skipped because content hasn't changed.

    Compares the SHA256 of the new content against the latest active version.
    Returns True if content is identical and skip is enabled.
    """
    if not _skip_unchanged():
        return False

    versions = repo.list_file_versions(file_id)
    if not versions:
        return False

    active = [v for v in versions if v.lifecycle_status == "active" and v.status == "READY"]
    if not active:
        return False

    latest = max(active, key=lambda v: v.version)
    if latest.sha256 == new_sha256:
        LOGGER.info(
            "skip reindex: file_id=%s sha256=%s matches active version v%d",
            file_id, new_sha256[:12], latest.version,
        )
        return True
    return False


def compare_versions(repo: Any, file_id: str, from_version: int, to_version: int) -> VersionDiff:
    """Compare metadata between two versions of the same file."""
    versions = repo.list_file_versions(file_id)
    v_map = {v.version: v for v in versions}

    if from_version not in v_map:
        raise ValueError(f"version {from_version} not found for file {file_id}")
    if to_version not in v_map:
        raise ValueError(f"version {to_version} not found for file {file_id}")

    v_from = v_map[from_version]
    v_to = v_map[to_version]

    meta_changes: Dict[str, Tuple[Any, Any]] = {}
    for attr in ("dataset_id", "ingest_engine", "lifecycle_status", "status"):
        old_val = getattr(v_from, attr, None)
        new_val = getattr(v_to, attr, None)
        if old_val != new_val:
            meta_changes[attr] = (old_val, new_val)

    return VersionDiff(
        file_id=file_id,
        from_version=from_version,
        to_version=to_version,
        sha256_changed=v_from.sha256 != v_to.sha256,
        size_changed=v_from.storage_path != v_to.storage_path,
        metadata_changes=meta_changes,
        from_version_id=v_from.file_version_id,
        to_version_id=v_to.file_version_id,
    )


def rollback_to_version(
    repo: Any,
    file_id: str,
    target_version: int,
) -> RollbackResult:
    """Rollback a file to a previous version.

    Creates a new version that copies the target version's content
    and marks the current active version as superseded.
    """
    versions = repo.list_file_versions(file_id)
    v_map = {v.version: v for v in versions}

    if target_version not in v_map:
        raise ValueError(f"target version {target_version} not found for file {file_id}")

    target = v_map[target_version]
    active = [v for v in versions if v.lifecycle_status == "active"]
    current = max(active, key=lambda v: v.version) if active else None

    if current and current.version == target_version:
        raise ValueError(f"version {target_version} is already the active version")

    needs_reindex = True
    if current and current.sha256 == target.sha256 and current.status == "READY":
        needs_reindex = False

    new_version = repo.create_file_version(
        tenant_id=target.tenant_id,
        space_id=target.space_id,
        file_id=file_id,
        dataset_id=target.dataset_id,
        sha256=target.sha256,
        storage_path=target.storage_path,
        ingest_engine=target.ingest_engine,
        status="PENDING" if needs_reindex else "READY",
        lifecycle_status="active",
        replaces_file_version_id=current.file_version_id if current else None,
    )

    job_id = ""
    if needs_reindex:
        job = repo.enqueue_ingest_job(
            tenant_id=target.tenant_id,
            space_id=target.space_id,
            file_version_id=new_version.file_version_id,
            job_type="rollback_reingest",
            dataset_id=target.dataset_id,
            ingest_engine=target.ingest_engine,
        )
        job_id = job.job_id

    LOGGER.info(
        "rollback: file=%s from=v%d to=v%d new=v%d reindex=%s",
        file_id,
        current.version if current else 0,
        target_version,
        new_version.version,
        needs_reindex,
    )

    return RollbackResult(
        file_id=file_id,
        rolled_back_from=current.version if current else 0,
        rolled_back_to=target_version,
        new_version=new_version.version,
        new_file_version_id=new_version.file_version_id,
        job_id=job_id,
        needs_reindex=needs_reindex,
    )


def enforce_max_versions(repo: Any, file_id: str) -> List[RetentionAction]:
    """Enforce maximum version count per file.

    Marks the oldest superseded versions beyond the limit as 'archived'.
    """
    max_v = _max_versions()
    if max_v <= 0:
        return []

    versions = repo.list_file_versions(file_id)
    if len(versions) <= max_v:
        return []

    sorted_versions = sorted(versions, key=lambda v: v.version, reverse=True)
    excess = sorted_versions[max_v:]

    actions: List[RetentionAction] = []
    for v in excess:
        if v.lifecycle_status in ("archived", "deleted"):
            continue
        repo.update_file_version_status(v.file_version_id, "ARCHIVED")
        actions.append(RetentionAction(
            file_version_id=v.file_version_id,
            file_id=file_id,
            version=v.version,
            lifecycle_status="archived",
            reason=f"exceeded max_versions={max_v}",
        ))

    if actions:
        LOGGER.info("version retention: archived %d versions for file %s", len(actions), file_id)
    return actions


def find_expired_versions(repo: Any) -> List[RetentionAction]:
    """Find superseded versions past retention period for cleanup.

    Returns a list of versions that should be cleaned up based on
    KB_VERSIONING_RETENTION_DAYS.
    """
    days = _retention_days()
    if days <= 0:
        return []

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    actions: List[RetentionAction] = []

    conn = repo._connect()
    try:
        rows = conn.execute(
            """SELECT file_version_id, file_id, version, lifecycle_status, updated_at
               FROM file_versions
               WHERE lifecycle_status = 'superseded' AND updated_at < ?
               ORDER BY updated_at ASC LIMIT 1000""",
            (cutoff.isoformat(),),
        ).fetchall()

        for r in rows:
            actions.append(RetentionAction(
                file_version_id=r["file_version_id"],
                file_id=r["file_id"],
                version=r["version"],
                lifecycle_status=r["lifecycle_status"],
                reason=f"superseded > {days} days",
            ))
    finally:
        conn.close()

    return actions


def get_version_timeline(repo: Any, file_id: str) -> List[Dict[str, Any]]:
    """Get full version timeline for a file with lifecycle transitions."""
    versions = repo.list_file_versions(file_id)
    timeline: List[Dict[str, Any]] = []

    for v in sorted(versions, key=lambda x: x.version):
        entry: Dict[str, Any] = {
            "version": v.version,
            "file_version_id": v.file_version_id,
            "sha256": v.sha256,
            "status": v.status,
            "lifecycle_status": v.lifecycle_status,
            "ingest_engine": v.ingest_engine,
            "dataset_id": v.dataset_id,
            "created_at": v.created_at.isoformat() if v.created_at else "",
            "updated_at": v.updated_at.isoformat() if v.updated_at else "",
            "replaces": v.replaces_file_version_id,
            "superseded_by": v.superseded_by_file_version_id,
            "canonical_doc_id": v.canonical_doc_id,
        }
        timeline.append(entry)

    return timeline
