from __future__ import annotations

import contextvars
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class RequestContext:
    request_id: str = ""
    actor: str = ""
    tenant_id: str = ""
    space_id: str = ""
    # B3 distributed tracing (aligned with grid-platform-mcp / grid-platform-go)
    trace_id: str = ""
    span_id: str = ""
    trace_sampled: str = ""
    # MCP business context
    domain: str = ""
    agent_id: str = ""
    run_id: str = ""
    kb_namespace: str = ""
    parent_actor: str = ""
    # data version for cache alignment with MCP dataset_version
    data_version: str = ""

    def log_context(self) -> str:
        """Compact key=value string for structured log lines."""
        parts = []
        if self.trace_id:
            parts.append(f"trace_id={self.trace_id}")
        if self.request_id:
            parts.append(f"request_id={self.request_id}")
        if self.tenant_id:
            parts.append(f"tenant={self.tenant_id}")
        if self.agent_id:
            parts.append(f"agent={self.agent_id}")
        if self.domain:
            parts.append(f"domain={self.domain}")
        return " ".join(parts) if parts else "-"


_ctx_var: contextvars.ContextVar[RequestContext] = contextvars.ContextVar("kb_request_context", default=RequestContext())


def set_request_context(ctx: RequestContext) -> None:
    _ctx_var.set(ctx)


def get_request_context() -> RequestContext:
    return _ctx_var.get()


def clear_request_context() -> None:
    _ctx_var.set(RequestContext())

