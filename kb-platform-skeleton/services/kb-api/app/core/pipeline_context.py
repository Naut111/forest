from __future__ import annotations

import contextvars
from typing import Optional

from .pipeline_registry import PipelineConfig


_pipeline_var: contextvars.ContextVar[Optional[PipelineConfig]] = contextvars.ContextVar(
    "kb_pipeline_context", default=None
)


def set_pipeline(cfg: PipelineConfig) -> None:
    _pipeline_var.set(cfg)


def get_pipeline() -> Optional[PipelineConfig]:
    return _pipeline_var.get()


def clear_pipeline() -> None:
    _pipeline_var.set(None)

