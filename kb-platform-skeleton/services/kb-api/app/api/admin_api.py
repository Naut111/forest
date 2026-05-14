from __future__ import annotations

"""Admin API — management endpoints for P1/P2/P3 features.

Provides REST endpoints for:
- Version management (rollback, timeline, diff)
- Batch embedding (create, progress, cancel)
- RBAC (assign/revoke roles, check permissions)
- Evaluation (create runs, record results, metrics)
- Governance (policies, deletion audit, PII scan)
- Tenant management (config, concurrency stats)
- Index tiering (tier info, auto-tier)
- Canary deployments (snapshots, create, promote, rollback)
- Cache stats
- Prompt routing (route query, risk assessment)
"""

import json
import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..core.request_context import get_request_context

LOGGER = logging.getLogger("kb.admin_api")
router = APIRouter(tags=["admin"])


# ── Version Management ──────────────────────────────────────────────

class VersionRollbackRequest(BaseModel):
    file_id: str
    target_version: int


class VersionRollbackResponse(BaseModel):
    status: str = "ok"
    file_id: str = ""
    rolled_back_to: int = 0
    new_version: int = 0
    new_file_version_id: str = ""
    job_id: str = ""
    needs_reindex: bool = False


class VersionDiffResponse(BaseModel):
    file_id: str = ""
    from_version: int = 0
    to_version: int = 0
    sha256_changed: bool = False
    metadata_changes: Dict[str, Any] = Field(default_factory=dict)


@router.post("/admin/versions/rollback", response_model=VersionRollbackResponse)
def rollback_version(req: VersionRollbackRequest) -> VersionRollbackResponse:
    from ..core.versioning import rollback_to_version
    from ..metadata.repository import get_repository
    repo = get_repository()
    try:
        result = rollback_to_version(repo, req.file_id, req.target_version)
        return VersionRollbackResponse(
            file_id=result.file_id,
            rolled_back_to=result.rolled_back_to,
            new_version=result.new_version,
            new_file_version_id=result.new_file_version_id,
            job_id=result.job_id,
            needs_reindex=result.needs_reindex,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/admin/versions/{file_id}/timeline")
def get_version_timeline(file_id: str) -> Dict[str, Any]:
    from ..core.versioning import get_version_timeline
    from ..metadata.repository import get_repository
    repo = get_repository()
    timeline = get_version_timeline(repo, file_id)
    return {"file_id": file_id, "versions": timeline}


@router.get("/admin/versions/{file_id}/diff")
def get_version_diff(file_id: str, from_v: int, to_v: int) -> VersionDiffResponse:
    from ..core.versioning import compare_versions
    from ..metadata.repository import get_repository
    repo = get_repository()
    try:
        diff = compare_versions(repo, file_id, from_v, to_v)
        return VersionDiffResponse(
            file_id=diff.file_id,
            from_version=diff.from_version,
            to_version=diff.to_version,
            sha256_changed=diff.sha256_changed,
            metadata_changes={k: {"old": v[0], "new": v[1]} for k, v in diff.metadata_changes.items()},
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# ── Batch Embedding ────────────────────────────────────────────────

class BatchEmbeddingRequest(BaseModel):
    dataset_id: str
    ingest_engine: str = "ragflow"
    file_version_ids: List[str] = Field(..., min_length=1)
    file_names: Optional[List[str]] = None


class BatchEmbeddingResponse(BaseModel):
    batch_id: str = ""
    status: str = ""
    total_files: int = 0
    progress_pct: float = 0.0


@router.post("/admin/batch-embedding", response_model=BatchEmbeddingResponse)
def create_batch_embedding(req: BatchEmbeddingRequest) -> BatchEmbeddingResponse:
    from ..ingest.batch_embedding import get_batch_manager
    rctx = get_request_context()
    mgr = get_batch_manager()
    try:
        batch = mgr.create_batch(
            tenant_id=rctx.tenant_id,
            space_id=rctx.space_id,
            dataset_id=req.dataset_id,
            ingest_engine=req.ingest_engine,
            file_version_ids=req.file_version_ids,
            file_names=req.file_names,
        )
        return BatchEmbeddingResponse(
            batch_id=batch.batch_id,
            status=batch.status,
            total_files=batch.total_files,
            progress_pct=batch.progress_pct,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/admin/batch-embedding/{batch_id}")
def get_batch_progress(batch_id: str) -> Dict[str, Any]:
    from ..ingest.batch_embedding import get_batch_manager
    mgr = get_batch_manager()
    batch = mgr.get_batch(batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="batch not found")
    items = mgr.list_batch_items(batch_id)
    return {
        "batch_id": batch.batch_id,
        "status": batch.status,
        "total": batch.total_files,
        "completed": batch.completed_files,
        "failed": batch.failed_files,
        "skipped": batch.skipped_files,
        "progress_pct": batch.progress_pct,
        "items": [
            {"item_id": i.item_id, "file_name": i.file_name, "status": i.status, "error": i.error}
            for i in items
        ],
    }


@router.post("/admin/batch-embedding/{batch_id}/cancel")
def cancel_batch(batch_id: str) -> Dict[str, str]:
    from ..ingest.batch_embedding import get_batch_manager
    mgr = get_batch_manager()
    mgr.cancel_batch(batch_id)
    return {"status": "cancelled", "batch_id": batch_id}


# ── RBAC ───────────────────────────────────────────────────────────

class RoleAssignRequest(BaseModel):
    user_id: str
    tenant_id: str
    space_id: str = "*"
    role: str


@router.post("/admin/rbac/assign")
def assign_role(req: RoleAssignRequest) -> Dict[str, Any]:
    from ..core.rbac import get_rbac_manager
    rctx = get_request_context()
    mgr = get_rbac_manager()
    try:
        assignment = mgr.assign_role(
            user_id=req.user_id, tenant_id=req.tenant_id,
            space_id=req.space_id, role=req.role, granted_by=rctx.actor,
        )
        return {"status": "ok", "assignment_id": assignment.assignment_id, "role": assignment.role}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/admin/rbac/check")
def check_permission(user_id: str, tenant_id: str, action: str, space_id: str = "*") -> Dict[str, Any]:
    from ..core.rbac import get_rbac_manager
    mgr = get_rbac_manager()
    decision = mgr.check_permission(user_id=user_id, tenant_id=tenant_id, space_id=space_id, action=action)
    return {"allowed": decision.allowed, "reason": decision.reason, "role": decision.role}


@router.get("/admin/rbac/users/{tenant_id}")
def list_tenant_users(tenant_id: str) -> Dict[str, Any]:
    from ..core.rbac import get_rbac_manager
    mgr = get_rbac_manager()
    users = mgr.list_tenant_users(tenant_id)
    return {"tenant_id": tenant_id, "users": [
        {"user_id": u.user_id, "role": u.role, "space_id": u.space_id} for u in users
    ]}


# ── Evaluation ─────────────────────────────────────────────────────

class EvalRunRequest(BaseModel):
    name: str
    dataset_id: str = ""
    pipeline: str = ""
    ab_tag: str = ""


class EvalQueryRequest(BaseModel):
    run_id: str
    query_text: str
    expected_doc_ids: List[str]
    retrieved_doc_ids: List[str]
    scores: Optional[List[float]] = None
    latency_ms: float = 0.0


@router.post("/admin/eval/runs")
def create_eval_run(req: EvalRunRequest) -> Dict[str, str]:
    from ..core.evaluation import get_evaluation_manager
    mgr = get_evaluation_manager()
    run_id = mgr.create_run(name=req.name, dataset_id=req.dataset_id,
                            pipeline=req.pipeline, ab_tag=req.ab_tag)
    return {"run_id": run_id, "status": "created"}


@router.post("/admin/eval/queries")
def record_eval_query(req: EvalQueryRequest) -> Dict[str, Any]:
    from ..core.evaluation import get_evaluation_manager
    mgr = get_evaluation_manager()
    metrics = mgr.record_query_result(
        run_id=req.run_id, query_text=req.query_text,
        expected_doc_ids=req.expected_doc_ids,
        retrieved_doc_ids=req.retrieved_doc_ids,
        scores=req.scores, latency_ms=req.latency_ms,
    )
    return {"status": "recorded", "metrics": metrics}


@router.post("/admin/eval/runs/{run_id}/finalize")
def finalize_eval_run(run_id: str) -> Dict[str, Any]:
    from ..core.evaluation import get_evaluation_manager
    mgr = get_evaluation_manager()
    metrics = mgr.finalize_run(run_id)
    return {
        "run_id": run_id,
        "status": "finalized",
        "metrics": {
            "recall@1": metrics.recall_at_1,
            "recall@3": metrics.recall_at_3,
            "recall@5": metrics.recall_at_5,
            "recall@10": metrics.recall_at_10,
            "mrr": metrics.mrr,
            "ndcg@10": metrics.ndcg_at_10,
            "avg_latency_ms": metrics.avg_latency_ms,
            "total_queries": metrics.total_queries,
        },
    }


@router.get("/admin/eval/runs")
def list_eval_runs(limit: int = 50) -> Dict[str, Any]:
    from ..core.evaluation import get_evaluation_manager
    mgr = get_evaluation_manager()
    runs = mgr.list_runs(limit=limit)
    return {"runs": [
        {"run_id": r.run_id, "name": r.name, "status": r.status,
         "total_queries": r.total_queries, "created_at": r.created_at,
         "recall@1": r.metrics.recall_at_1, "mrr": r.metrics.mrr}
        for r in runs
    ]}


@router.get("/admin/eval/online-stats")
def get_online_eval_stats(ab_tag: str = "", since: str = "", until: str = "") -> Dict[str, Any]:
    from ..core.evaluation import get_evaluation_manager
    mgr = get_evaluation_manager()
    return mgr.get_online_stats(ab_tag=ab_tag, since=since, until=until)


# ── Governance ─────────────────────────────────────────────────────

class RetentionPolicyRequest(BaseModel):
    tenant_id: str = "*"
    namespace: str = "*"
    retention_days: int = 30
    auto_purge: bool = False
    pii_scan: bool = False
    allowed_extensions: Optional[List[str]] = None
    max_file_size_bytes: int = 0


@router.post("/admin/governance/policies")
def set_governance_policy(req: RetentionPolicyRequest) -> Dict[str, Any]:
    from ..core.governance import get_governance_manager
    mgr = get_governance_manager()
    policy = mgr.set_retention_policy(
        tenant_id=req.tenant_id, namespace=req.namespace,
        retention_days=req.retention_days, auto_purge=req.auto_purge,
        pii_scan=req.pii_scan, allowed_extensions=req.allowed_extensions,
        max_file_size_bytes=req.max_file_size_bytes,
    )
    return {"status": "ok", "policy_id": policy.policy_id}


@router.get("/admin/governance/deletion-history")
def get_deletion_history(tenant_id: str = "", limit: int = 100) -> Dict[str, Any]:
    from ..core.governance import get_governance_manager
    mgr = get_governance_manager()
    history = mgr.get_deletion_history(tenant_id=tenant_id, limit=limit)
    return {"items": history, "total": len(history)}


@router.get("/admin/governance/purgeable")
def get_purgeable_items() -> Dict[str, Any]:
    from ..core.governance import get_governance_manager
    mgr = get_governance_manager()
    candidates = mgr.find_purgeable()
    return {"items": [
        {"audit_id": c.audit_id, "file_id": c.file_id, "tenant_id": c.tenant_id,
         "original_name": c.original_name, "retention_until": c.retention_until}
        for c in candidates
    ]}


class PIIScanRequest(BaseModel):
    text: str


@router.post("/admin/governance/pii-scan")
def scan_pii(req: PIIScanRequest) -> Dict[str, Any]:
    from ..core.governance import get_governance_manager
    mgr = get_governance_manager()
    result = mgr.scan_pii(req.text)
    return {"has_pii": result.has_pii, "findings": result.findings, "total_matches": result.total_matches}


# ── Tenant Management ──────────────────────────────────────────────

@router.get("/admin/tenants/{tenant_id}/stats")
def get_tenant_stats(tenant_id: str) -> Dict[str, Any]:
    from ..core.tenant_isolation import get_tenant_manager
    mgr = get_tenant_manager()
    return mgr.get_tenant_stats(tenant_id)


@router.get("/admin/tenants/{tenant_id}/quota")
def get_tenant_quota(tenant_id: str) -> Dict[str, Any]:
    from ..core.quota import get_quota_manager
    mgr = get_quota_manager()
    info = mgr.get_quota_info(tenant_id)
    return {
        "tenant_id": tenant_id,
        "storage": {"used": info.used_storage_bytes, "max": info.max_storage_bytes, "remaining": info.storage_remaining},
        "files": {"used": info.used_file_count, "max": info.max_file_count, "remaining": info.files_remaining},
        "queries": {"used": info.used_daily_queries, "max": info.max_daily_queries, "remaining": info.queries_remaining},
    }


# ── Index Tiering ──────────────────────────────────────────────────

@router.get("/admin/tiering/overview")
def get_tiering_overview() -> Dict[str, Any]:
    from ..core.index_tiering import get_tiering_manager
    mgr = get_tiering_manager()
    tiers = mgr.get_all_tiers()
    return {tier: [
        {"dataset_id": d.dataset_id, "access_count": d.access_count,
         "last_accessed": d.last_accessed_at, "shard_count": d.shard_count}
        for d in datasets
    ] for tier, datasets in tiers.items()}


@router.post("/admin/tiering/auto-tier")
def run_auto_tiering() -> Dict[str, Any]:
    from ..core.index_tiering import get_tiering_manager
    mgr = get_tiering_manager()
    actions = mgr.auto_tier()
    return {"actions": [
        {"dataset_id": a.dataset_id, "from": a.from_tier, "to": a.to_tier, "reason": a.reason}
        for a in actions
    ]}


# ── Canary & Rollback ─────────────────────────────────────────────

class SnapshotRequest(BaseModel):
    name: str
    config: Dict[str, Any]
    description: str = ""
    set_active: bool = False


class CanaryRequest(BaseModel):
    name: str
    baseline_snapshot_id: str
    canary_snapshot_id: str
    rollout_pct: float = 10.0


@router.post("/admin/canary/snapshots")
def save_snapshot(req: SnapshotRequest) -> Dict[str, str]:
    from ..core.canary import get_canary_manager
    rctx = get_request_context()
    mgr = get_canary_manager()
    sid = mgr.save_snapshot(
        name=req.name, config=req.config, description=req.description,
        created_by=rctx.actor, set_active=req.set_active,
    )
    return {"snapshot_id": sid, "status": "saved"}


@router.get("/admin/canary/snapshots")
def list_snapshots() -> Dict[str, Any]:
    from ..core.canary import get_canary_manager
    mgr = get_canary_manager()
    snaps = mgr.list_snapshots()
    return {"snapshots": [
        {"snapshot_id": s.snapshot_id, "name": s.name, "is_active": s.is_active,
         "created_at": s.created_at, "created_by": s.created_by}
        for s in snaps
    ]}


@router.post("/admin/canary/deploy")
def create_canary(req: CanaryRequest) -> Dict[str, str]:
    from ..core.canary import get_canary_manager
    mgr = get_canary_manager()
    deploy_id = mgr.create_canary(
        name=req.name, baseline_snapshot_id=req.baseline_snapshot_id,
        canary_snapshot_id=req.canary_snapshot_id, rollout_pct=req.rollout_pct,
    )
    return {"deploy_id": deploy_id, "status": "active"}


@router.post("/admin/canary/{deploy_id}/promote")
def promote_canary(deploy_id: str) -> Dict[str, str]:
    from ..core.canary import get_canary_manager
    mgr = get_canary_manager()
    ok = mgr.promote_canary(deploy_id)
    if not ok:
        raise HTTPException(status_code=404, detail="deployment not found or not active")
    return {"deploy_id": deploy_id, "status": "promoted"}


@router.post("/admin/canary/snapshots/{snapshot_id}/restore")
def restore_snapshot(snapshot_id: str) -> Dict[str, str]:
    from ..core.canary import get_canary_manager
    mgr = get_canary_manager()
    snap = mgr.restore_snapshot(snapshot_id)
    if not snap:
        raise HTTPException(status_code=404, detail="snapshot not found")
    return {"snapshot_id": snapshot_id, "status": "restored"}


# ── Cache Stats ────────────────────────────────────────────────────

@router.get("/admin/cache/stats")
def get_cache_stats() -> Dict[str, Any]:
    from ..core.cache_consistency import get_multi_cache
    cache = get_multi_cache()
    return cache.get_stats()


# ── Prompt Router & Decision Engine ────────────────────────────────

class RouteQueryRequest(BaseModel):
    query: str
    fitness_level: str = "moderate"
    altitude_m: float = 0
    severity: str = ""
    symptoms: List[str] = Field(default_factory=list)


@router.post("/admin/router/route")
def route_query(req: RouteQueryRequest) -> Dict[str, Any]:
    from ..core.prompt_router import PromptRouter, UserProfile, EnvironmentContext, SymptomSignal
    router_instance = PromptRouter()
    profile = UserProfile(fitness_level=req.fitness_level) if req.fitness_level else None
    env = EnvironmentContext(altitude_m=req.altitude_m) if req.altitude_m else None
    symptoms = SymptomSignal(symptoms=req.symptoms, severity=req.severity) if req.symptoms or req.severity else None

    decision = router_instance.route(req.query, user_profile=profile, environment=env, symptoms=symptoms)
    return {
        "route": decision.route,
        "confidence": decision.confidence,
        "escalation_needed": decision.escalation_needed,
        "sub_routes": decision.sub_routes,
        "factors": decision.factors,
    }


class RiskAssessmentRequest(BaseModel):
    altitude_m: float = 0
    temperature_c: float = 20.0
    wind_speed_kmh: float = 0
    heart_rate_bpm: Optional[float] = None
    spo2_pct: Optional[float] = None
    fatigue_score: float = 0
    lightning_risk: bool = False


@router.post("/admin/decision/assess-risk")
def assess_risk(req: RiskAssessmentRequest) -> Dict[str, Any]:
    from ..core.realtime_decision import (
        RealtimeDecisionEngine, WeatherData, AltitudeData, VitalSigns,
    )
    engine = RealtimeDecisionEngine()
    weather = WeatherData(
        temperature_c=req.temperature_c, wind_speed_kmh=req.wind_speed_kmh,
        lightning_risk=req.lightning_risk,
    )
    altitude = AltitudeData(current_altitude_m=req.altitude_m)
    vitals = VitalSigns(
        heart_rate_bpm=req.heart_rate_bpm, spo2_pct=req.spo2_pct,
        fatigue_score=req.fatigue_score,
    )
    result = engine.assess_risk(weather=weather, altitude=altitude, vitals=vitals)
    return {
        "composite_score": result.composite_score,
        "level": result.level,
        "should_stop": result.should_stop,
        "factors": [{"name": f.name, "score": f.score, "detail": f.detail} for f in result.factors],
        "recommendations": result.recommendations,
        "alerts": result.alerts,
        "assessed_at": result.assessed_at,
    }
