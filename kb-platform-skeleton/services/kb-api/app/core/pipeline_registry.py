from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .registry import DatasetDef, RegistryError
from .request_context import RequestContext


@dataclass(frozen=True)
class PipelineConfig:
    id: str
    description: str = ""
    fusion: Dict[str, Any] = None  # type: ignore[assignment]
    rerank: Dict[str, Any] = None  # type: ignore[assignment]
    ragflow: Dict[str, Any] = None  # type: ignore[assignment]

    def normalized(self) -> "PipelineConfig":
        return PipelineConfig(
            id=self.id,
            description=self.description,
            fusion=dict(self.fusion or {}),
            rerank=dict(self.rerank or {}),
            ragflow=dict(self.ragflow or {}),
        )


def _pipelines_path() -> str:
    return os.getenv("KB_PIPELINES_CONFIG", "./configs/pipelines.yaml") or "./configs/pipelines.yaml"


def _load_yaml(path: str) -> dict:
    p = Path(path).expanduser()
    if not p.exists():
        raise RegistryError(f"pipelines config not found: {path}")
    try:
        import yaml  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RegistryError("missing dependency: pyyaml") from exc
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise RegistryError(f"invalid pipelines yaml: {path}")
    return raw


_cache: Optional[Tuple[str, Dict[str, PipelineConfig], Dict[str, Any]]] = None


def load_pipelines_cached() -> Tuple[Dict[str, PipelineConfig], Dict[str, Any]]:
    global _cache
    path = _pipelines_path()
    if _cache is not None and _cache[0] == path:
        return _cache[1], _cache[2]

    raw = _load_yaml(path)
    pipelines: Dict[str, PipelineConfig] = {}
    for item in (raw.get("pipelines") or []):
        if not isinstance(item, dict):
            continue
        pid = str(item.get("id") or "").strip()
        if not pid:
            continue
        pipelines[pid] = PipelineConfig(
            id=pid,
            description=str(item.get("description") or "").strip(),
            fusion=dict(item.get("fusion") or {}),
            rerank=dict(item.get("rerank") or {}),
            ragflow=dict(item.get("ragflow") or {}),
        ).normalized()

    routing = raw.get("routing") if isinstance(raw.get("routing"), dict) else {}
    _cache = (path, pipelines, dict(routing))
    return pipelines, dict(routing)


def _stable_bucket(rctx: RequestContext) -> float:
    seed = (rctx.request_id or rctx.actor or f"{rctx.tenant_id}:{rctx.space_id}" or "anon").encode("utf-8")
    h = hashlib.sha256(seed).hexdigest()
    # 取前 8 bytes 做 bucket
    v = int(h[:16], 16)
    return (v % 10000) / 10000.0


def _dataset_namespaces(datasets: Dict[str, DatasetDef]) -> List[str]:
    out = sorted({d.namespace for d in datasets.values() if d and d.namespace})
    return out


def select_pipeline(
    *,
    rctx: RequestContext,
    datasets: Dict[str, DatasetDef],
) -> PipelineConfig:
    pipelines, routing = load_pipelines_cached()
    default_id = str(routing.get("default_pipeline") or "default_v1").strip() or "default_v1"
    bucket = _stable_bucket(rctx)
    namespaces = _dataset_namespaces(datasets)

    rules = routing.get("rules") if isinstance(routing.get("rules"), list) else []
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        match = rule.get("match") if isinstance(rule.get("match"), dict) else {}
        pipeline_id = str(rule.get("pipeline") or "").strip()
        if not pipeline_id:
            continue
        rollout = rule.get("rollout")
        try:
            rollout_f = float(rollout) if rollout is not None else 1.0
        except (TypeError, ValueError):
            rollout_f = 1.0
        rollout_f = max(0.0, min(rollout_f, 1.0))

        ok = True
        tenant = str(match.get("tenant_id") or "").strip()
        space = str(match.get("space_id") or "").strip()
        ns = str(match.get("namespace") or "").strip()
        if tenant and tenant != rctx.tenant_id:
            ok = False
        if space and space != rctx.space_id:
            ok = False
        if ns and ns not in namespaces:
            ok = False
        if not ok:
            continue
        if bucket >= rollout_f:
            continue
        chosen = pipelines.get(pipeline_id)
        if chosen:
            return chosen

    chosen = pipelines.get(default_id) or pipelines.get("default_v1")
    if chosen:
        return chosen
    # 极端兜底：无配置时返回空 pipeline
    return PipelineConfig(id=default_id, fusion={}, rerank={}, ragflow={}).normalized()

