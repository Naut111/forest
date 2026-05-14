from __future__ import annotations

"""HTTP 应用入口（FastAPI）。

职责：
- 提供 HTTP 路由入口，并挂载文件接口与 MCP 路由
- 平台协议对齐：B3 tracing、内部服务认证、结构化错误、Prometheus 指标
"""

import logging
import os
import threading
import time
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from ..core.config import load_config
from ..core.error_codes import (
    KBACLError,
    KBBackpressureError,
    KBUpstreamError,
    KBUpstreamTimeout,
    KBValidationError,
)
from ..core.logging_config import configure_logging
from ..core.models import SearchRequest, SearchResponse
from ..core.request_context import RequestContext, clear_request_context, get_request_context, set_request_context
from ..core.registry import get_registry_cached
from ..core.search_service import run_search
from ..ingest.worker import request_shutdown as _request_ingest_shutdown, run_worker_loop
from ..mcp.server import router as mcp_router
from .files_api import router as files_router
from .admin_api import router as admin_router
from .agriculture_api import router as agriculture_router
from .agriculture_search_api import router as agriculture_search_router


configure_logging()

LOGGER = logging.getLogger("kb.api")

# ---- Internal service auth config ----
_internal_token = (os.getenv("KB_INTERNAL_TOKEN", "") or "").strip()
_auth_mode = (os.getenv("KB_AUTH_MODE", "strict") or "strict").strip().lower()
_AUTH_SKIP_PATHS = {"/health", "/ready", "/metrics", "/openapi.json", "/docs", "/redoc"}

app = FastAPI(title="KB API", version="0.4.0")
app.include_router(files_router, prefix="/api/kb")
app.include_router(admin_router, prefix="/api/kb")
app.include_router(agriculture_router, prefix="/api/kb")
app.include_router(agriculture_search_router, prefix="/api/kb")

# 入库 Worker（仅用于单机/联调模式）
_ingest_worker_thread: threading.Thread | None = None
_enable_ingest_worker = (os.getenv("KB_ENABLE_INGEST_WORKER", "") or "false").strip().lower() in {"1", "true", "yes"}
_ingest_worker_poll_sec = int(os.getenv("KB_INGEST_POLL_INTERVAL_SEC", "2") or "2")

_enable_local_mcp = (os.getenv("KB_ENABLE_LOCAL_MCP_SERVER", "") or "false").strip().lower() in {"1", "true", "yes"}
if _enable_local_mcp:
    app.include_router(mcp_router)

_enable_mcp_external = (os.getenv("KB_MCP_EXTERNAL_ENABLED", "") or "false").strip().lower() in {"1", "true", "yes"}
if _enable_mcp_external:
    from ..mcp.external_server import router as mcp_ext_router
    app.include_router(mcp_ext_router)

# ---- Prometheus metrics ----
KB_SEARCH_REQUESTS = Counter(
    "kb_search_requests_total",
    "Total search requests",
    ["tenant", "kb_namespace", "status"],
)
KB_SEARCH_DURATION = Histogram(
    "kb_search_duration_seconds",
    "Search request latency",
    ["tenant", "kb_namespace"],
    buckets=(0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)
KB_SEARCH_ITEMS_RETURNED = Histogram(
    "kb_search_items_returned",
    "Number of items returned per search",
    ["tenant", "kb_namespace"],
    buckets=(0, 1, 2, 3, 5, 10, 20, 50),
)
KB_CACHE_HITS = Counter("kb_cache_hits_total", "Search cache hits")
KB_CACHE_MISSES = Counter("kb_cache_misses_total", "Search cache misses")
KB_UPSTREAM_REQUESTS = Counter(
    "kb_upstream_requests_total",
    "Upstream provider requests",
    ["upstream", "status"],
)
KB_UPSTREAM_DURATION = Histogram(
    "kb_upstream_duration_seconds",
    "Upstream provider latency",
    ["upstream"],
    buckets=(0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0),
)
KB_BACKPRESSURE_REJECTED = Counter("kb_backpressure_rejected_total", "Backpressure rejections")
KB_RATE_LIMITED = Counter("kb_rate_limited_total", "Rate-limited requests", ["tenant"])


@app.on_event("startup")
def _validate_config_on_startup() -> None:
    from ..core.config_validator import validate_config
    validate_config()


@app.on_event("startup")
def _maybe_start_ingest_worker() -> None:
    global _ingest_worker_thread
    if not _enable_ingest_worker:
        return
    if _ingest_worker_thread and _ingest_worker_thread.is_alive():
        return
    _ingest_worker_thread = threading.Thread(
        target=run_worker_loop,
        kwargs={"poll_interval_sec": max(1, _ingest_worker_poll_sec)},
        daemon=True,
        name="kb-ingest-worker",
    )
    _ingest_worker_thread.start()
    LOGGER.info("ingest worker started (poll_interval_sec=%s)", max(1, _ingest_worker_poll_sec))


@app.on_event("shutdown")
def _graceful_shutdown() -> None:
    """Signal the ingest worker to stop and wait for it to finish."""
    if _ingest_worker_thread and _ingest_worker_thread.is_alive():
        LOGGER.info("shutting down ingest worker...")
        _request_ingest_shutdown()
        _ingest_worker_thread.join(timeout=30)
        if _ingest_worker_thread.is_alive():
            LOGGER.warning("ingest worker did not stop within 30s")
        else:
            LOGGER.info("ingest worker stopped cleanly")

    # Close Ragflow connection pool
    try:
        from ..adapters.ragflow import RagflowClient
        if RagflowClient._session is not None:
            RagflowClient._session.close()
            RagflowClient._session = None
            LOGGER.info("ragflow HTTP session closed")
    except Exception:
        pass


# ---- Global exception handlers (改造项 2) ----

@app.exception_handler(KBValidationError)
async def _handle_validation_error(request: Request, exc: KBValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content=exc.to_response())


@app.exception_handler(KBACLError)
async def _handle_acl_error(request: Request, exc: KBACLError) -> JSONResponse:
    return JSONResponse(status_code=403, content=exc.to_response())


@app.exception_handler(KBUpstreamError)
async def _handle_upstream_error(request: Request, exc: KBUpstreamError) -> JSONResponse:
    return JSONResponse(status_code=502, content=exc.to_response())


@app.exception_handler(KBUpstreamTimeout)
async def _handle_upstream_timeout(request: Request, exc: KBUpstreamTimeout) -> JSONResponse:
    return JSONResponse(status_code=504, content=exc.to_response())


@app.exception_handler(KBBackpressureError)
async def _handle_backpressure_error(request: Request, exc: KBBackpressureError) -> JSONResponse:
    KB_BACKPRESSURE_REJECTED.inc()
    return JSONResponse(status_code=503, content=exc.to_response())


# ---- Middleware: internal service auth (改造项 3) ----

@app.middleware("http")
async def _internal_auth(request: Request, call_next):  # type: ignore[no-untyped-def]
    if _auth_mode == "off" or not _internal_token:
        return await call_next(request)

    path = request.url.path.rstrip("/")
    if path in _AUTH_SKIP_PATHS:
        return await call_next(request)

    token_from_header = ""
    auth_header = (request.headers.get("Authorization") or "").strip()
    if auth_header.lower().startswith("bearer "):
        token_from_header = auth_header[7:].strip()
    if not token_from_header:
        token_from_header = (request.headers.get("X-Internal-Token") or "").strip()

    if token_from_header != _internal_token:
        return JSONResponse(
            status_code=401,
            content={"code": 2003, "message": "unauthorized", "retriable": False, "retry_after_ms": 0, "kind": "auth"},
        )
    return await call_next(request)


# ---- Middleware: per-tenant rate limiting ----

@app.middleware("http")
async def _rate_limit(request: Request, call_next):  # type: ignore[no-untyped-def]
    path = request.url.path.rstrip("/")
    if path in _AUTH_SKIP_PATHS:
        return await call_next(request)

    from ..core.rate_limiter import get_rate_limiter
    tenant_id = _h(request, "X-Tenant-Id", "X-Tenant-ID", "x-domain") or "default"
    if not get_rate_limiter().allow(tenant_id):
        KB_RATE_LIMITED.labels(tenant=tenant_id).inc()
        return JSONResponse(
            status_code=429,
            content={
                "code": 4002,
                "message": "rate limit exceeded",
                "retriable": True,
                "retry_after_ms": 1000,
                "kind": "rate_limited",
            },
        )
    return await call_next(request)


# ---- Middleware: request context with B3 tracing + MCP headers (改造项 1 + 4) ----

def _h(request: Request, *names: str) -> str:
    """Extract first non-empty header value (case-insensitive)."""
    for name in names:
        val = (request.headers.get(name) or "").strip()
        if val:
            return val
    return ""


@app.middleware("http")
async def _attach_request_context(request: Request, call_next):  # type: ignore[no-untyped-def]
    try:
        # B3 tracing headers (aligned with grid-platform-mcp and grid-platform-go Zipkin)
        trace_id = _h(request, "x-b3-traceid", "X-B3-TraceId")
        span_id = _h(request, "x-b3-spanid", "X-B3-SpanId")
        trace_sampled = _h(request, "x-b3-sampled", "X-B3-Sampled")

        # MCP business context headers
        domain = _h(request, "x-domain")
        agent_id = _h(request, "x-agent-id")
        run_id = _h(request, "x-run-id")
        kb_namespace = _h(request, "x-kb-namespace")
        parent_actor = _h(request, "x-parent-actor")
        data_version = _h(request, "x-dataset-version")

        # Original headers with MCP fallback (改造项 4: x-domain -> tenant_id)
        request_id = _h(request, "X-Request-Id", "X-Request-ID") or run_id
        actor = _h(request, "X-Actor", "X-Verified-User") or parent_actor
        tenant_id = _h(request, "X-Tenant-Id", "X-Tenant-ID") or domain or "default"
        space_id = _h(request, "X-Space-Id", "X-Space-ID") or "default"

        set_request_context(
            RequestContext(
                request_id=request_id,
                actor=actor,
                tenant_id=tenant_id,
                space_id=space_id,
                trace_id=trace_id,
                span_id=span_id,
                trace_sampled=trace_sampled,
                domain=domain,
                agent_id=agent_id,
                run_id=run_id,
                kb_namespace=kb_namespace,
                parent_actor=parent_actor,
                data_version=data_version,
            )
        )
        return await call_next(request)
    finally:
        clear_request_context()


# ---- Health / readiness endpoints (改造项 6) ----

@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.head("/health")
def health_head() -> Response:
    return Response(status_code=200)


@app.get("/ready")
def readiness() -> Response:
    """Deep health check for upstream circuit breakers (e.g. MCP ProviderProtection)."""
    import datetime as _dt

    checks: Dict[str, str] = {}
    overall = "ready"

    # Check Ragflow connectivity
    try:
        import requests as _requests
        from ..adapters.ragflow import load_config as _rf_config
        rf_cfg = _rf_config()
        resp = _requests.get(
            f"{rf_cfg.base_url}/api/v1/datasets",
            params={"page": 1, "page_size": 1},
            timeout=3,
            verify=rf_cfg.verify_tls,
        )
        checks["ragflow"] = "ok" if resp.status_code < 500 else "fail"
    except Exception:
        checks["ragflow"] = "fail"

    # Check metadata repository
    try:
        from ..metadata.repository import get_repository
        repo = get_repository()
        repo.health_check()
        checks["metadata"] = "ok"
    except Exception:
        checks["metadata"] = "fail"

    if any(v == "fail" for v in checks.values()):
        overall = "degraded" if checks.get("metadata") == "ok" else "unhealthy"

    status_code = 200 if overall == "ready" else 503
    body = {
        "status": overall,
        "checks": checks,
        "timestamp": _dt.datetime.now(_dt.timezone.utc).isoformat(),
    }
    return JSONResponse(content=body, status_code=status_code)


# ---- Prometheus /metrics endpoint (改造项 7) ----

@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---- Search endpoints ----

@app.post("/kb/search", response_model=SearchResponse)
def kb_search(req: SearchRequest) -> SearchResponse:
    rctx = get_request_context()
    t0 = time.perf_counter()
    status = "ok"
    try:
        result = run_search(req)
        KB_SEARCH_ITEMS_RETURNED.labels(
            tenant=rctx.tenant_id, kb_namespace=rctx.kb_namespace,
        ).observe(len(result.items))
        return result
    except (KBValidationError, KBACLError, KBBackpressureError, KBUpstreamError, KBUpstreamTimeout):
        status = "error"
        raise
    except ValueError as exc:
        status = "error"
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        status = "error"
        raise
    finally:
        elapsed = time.perf_counter() - t0
        KB_SEARCH_REQUESTS.labels(
            tenant=rctx.tenant_id, kb_namespace=rctx.kb_namespace, status=status,
        ).inc()
        KB_SEARCH_DURATION.labels(
            tenant=rctx.tenant_id, kb_namespace=rctx.kb_namespace,
        ).observe(elapsed)


@app.post("/kb/search/stream")
def kb_search_stream(req: SearchRequest) -> Response:
    """SSE streaming search — emits items one-by-one as server-sent events.

    Event types:
    - item: a single SearchItem (JSON)
    - meta: search metadata (JSON)
    - done: end-of-stream marker
    - error: error message
    """
    import json
    from fastapi.responses import StreamingResponse

    rctx = get_request_context()
    t0 = time.perf_counter()

    def _generate():
        status = "ok"
        try:
            result = run_search(req)
            for item in result.items:
                yield f"event: item\ndata: {json.dumps(item.model_dump(), ensure_ascii=False, default=str)}\n\n"
            if result.meta:
                yield f"event: meta\ndata: {json.dumps(result.meta, ensure_ascii=False, default=str)}\n\n"
            if result.error:
                yield f"event: error\ndata: {json.dumps({'error': result.error}, ensure_ascii=False)}\n\n"
            yield "event: done\ndata: {}\n\n"
        except Exception as exc:
            status = "error"
            yield f"event: error\ndata: {json.dumps({'error': str(exc)}, ensure_ascii=False)}\n\n"
            yield "event: done\ndata: {}\n\n"
        finally:
            elapsed = time.perf_counter() - t0
            KB_SEARCH_REQUESTS.labels(
                tenant=rctx.tenant_id, kb_namespace=rctx.kb_namespace, status=status,
            ).inc()
            KB_SEARCH_DURATION.labels(
                tenant=rctx.tenant_id, kb_namespace=rctx.kb_namespace,
            ).observe(elapsed)

    return StreamingResponse(
        _generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def _default_dataset_ids_for_namespace(namespace: str) -> list[str]:
    ns = (namespace or "").strip()
    if not ns:
        return []
    _, datasets = get_registry_cached()
    out = [d.dataset_id for d in datasets.values() if (d.namespace or "").strip() == ns and d.status == "active"]
    return sorted(set(out))


class ExternalSearchReturn(BaseModel):
    include_quote: bool | None = None
    include_title: bool | None = None
    include_uri: bool | None = None
    max_quote_chars: int | None = None


class ExternalSearchRequest(BaseModel):
    """对齐 grid-platform-mcp 的 kb.search 外部合同（POST /v1/search）。

    说明：
    - `kb_namespace` 用于选择默认 dataset（当未提供 dataset_ids 时）。
    - `return` 用于控制最小披露（quote/title/uri 等）。
    - `sources` 为扩展字段：若不提供，默认只走 ragflow。
    """

    model_config = ConfigDict(populate_by_name=True)

    query: str = Field(..., min_length=1)
    kb_namespace: str = Field(..., min_length=1)
    dataset_ids: list[str] = Field(default_factory=list)
    topk: int = Field(5, ge=1)
    min_score: float = Field(0.2, ge=0, le=1)
    filters: dict[str, str] | None = None
    return_: ExternalSearchReturn | None = Field(default=None, alias="return")
    sources: list[str] | None = None

    # 兼容旧字段（若外部调用方未使用 `return` 结构）
    include_quote: bool | None = None
    quote_max_chars: int | None = None

    # 多轮对话支持
    conversation_history: list[dict[str, str]] | None = None


@app.post("/v1/search", response_model=SearchResponse)
def v1_search(req: ExternalSearchRequest) -> SearchResponse:
    rctx = get_request_context()
    ns = req.kb_namespace
    t0 = time.perf_counter()
    status = "ok"

    # 1) dataset_ids：优先使用调用方显式传入；否则按 kb_namespace 选择默认 dataset
    dataset_ids = [x.strip() for x in (req.dataset_ids or []) if x and x.strip()]
    if not dataset_ids:
        dataset_ids = _default_dataset_ids_for_namespace(req.kb_namespace)
    if not dataset_ids:
        raise KBValidationError(
            f"no active datasets for kb_namespace={req.kb_namespace!r}; provide dataset_ids explicitly",
        )

    # 2) 最小披露：优先 return.include_quote/max_quote_chars；其次兼容 include_quote/quote_max_chars
    include_quote = bool(req.include_quote) if req.include_quote is not None else False
    quote_max_chars = int(req.quote_max_chars) if req.quote_max_chars is not None else 120
    if req.return_ is not None:
        if req.return_.include_quote is not None:
            include_quote = bool(req.return_.include_quote)
        if req.return_.max_quote_chars is not None:
            quote_max_chars = int(req.return_.max_quote_chars)

    # 3) sources：外部合同默认只走 ragflow；若需要混合召回，可显式传入 sources
    raw_sources = req.sources or ["ragflow"]
    allow = {"ragflow", "mcp", "ultrarag"}
    sources = [s for s in [x.strip() for x in raw_sources if x and x.strip()] if s in allow]
    if not sources:
        sources = ["ragflow"]

    # 4) conversation_history：将外部 dict 格式转为 ConversationTurn
    conv_turns = None
    if req.conversation_history:
        from ..core.models import ConversationTurn
        conv_turns = [
            ConversationTurn(role=t.get("role", "user"), content=t.get("content", ""))
            for t in req.conversation_history
            if t.get("content")
        ] or None

    inner = SearchRequest(
        query=req.query,
        dataset_ids=dataset_ids,
        sources=sources,  # type: ignore[arg-type]
        topk=req.topk,
        min_score=req.min_score,
        include_quote=include_quote,
        quote_max_chars=quote_max_chars,
        attribute_filters=req.filters,
        conversation_history=conv_turns,
    )

    try:
        result = run_search(inner)
        KB_SEARCH_ITEMS_RETURNED.labels(tenant=rctx.tenant_id, kb_namespace=ns).observe(len(result.items))
        return result
    except (KBValidationError, KBACLError, KBBackpressureError, KBUpstreamError, KBUpstreamTimeout):
        status = "error"
        raise
    except ValueError as exc:
        status = "error"
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        status = "error"
        raise
    finally:
        elapsed = time.perf_counter() - t0
        KB_SEARCH_REQUESTS.labels(tenant=rctx.tenant_id, kb_namespace=ns, status=status).inc()
        KB_SEARCH_DURATION.labels(tenant=rctx.tenant_id, kb_namespace=ns).observe(elapsed)


# ---- Feedback endpoints ----

class FeedbackSubmitRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    rating: str = Field(..., description="up | down | neutral")
    query: str = Field("", description="Original query text")
    search_request_id: str = Field("", description="Request ID from the search response")
    comment: str = Field("", description="User comment")
    relevance_scores: list[float] | None = Field(None, description="Per-item relevance scores (0-1)")
    cited_doc_ids: list[str] | None = Field(None, description="Doc IDs the user marked as relevant")


class FeedbackSubmitResponse(BaseModel):
    feedback_id: str = ""
    status: str = "ok"


class FeedbackStatsResponse(BaseModel):
    total: int = 0
    up: int = 0
    down: int = 0
    neutral: int = 0
    satisfaction_rate: float = 0.0


@app.post("/kb/feedback", response_model=FeedbackSubmitResponse)
def submit_feedback(req: FeedbackSubmitRequest) -> FeedbackSubmitResponse:
    from ..core.feedback import get_feedback_store
    rctx = get_request_context()
    store = get_feedback_store()
    fid = store.submit(
        rating=req.rating,
        query=req.query,
        search_request_id=req.search_request_id,
        tenant_id=rctx.tenant_id,
        space_id=rctx.space_id,
        actor=rctx.actor,
        trace_id=rctx.trace_id,
        comment=req.comment,
        relevance_scores=req.relevance_scores,
        cited_doc_ids=req.cited_doc_ids,
    )
    return FeedbackSubmitResponse(feedback_id=fid, status="ok")


@app.get("/kb/feedback/stats", response_model=FeedbackStatsResponse)
def get_feedback_stats(tenant_id: str = "", since: str = "", until: str = "") -> FeedbackStatsResponse:
    from ..core.feedback import get_feedback_store
    store = get_feedback_store()
    stats = store.get_stats(tenant_id=tenant_id, since=since, until=until)
    return FeedbackStatsResponse(
        total=stats.total, up=stats.up, down=stats.down,
        neutral=stats.neutral, satisfaction_rate=stats.satisfaction_rate,
    )
