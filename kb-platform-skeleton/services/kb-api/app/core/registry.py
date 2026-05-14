from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


@dataclass(frozen=True)
class NamespaceDef:
    name: str
    description: str = ""


@dataclass(frozen=True)
class DatasetDef:
    dataset_id: str
    namespace: str
    title: str = ""
    source_uri: str = ""
    status: str = "active"  # active|disabled|deleted (convention)
    # Multi-tenant ACL: empty => allow all (backward compatible)
    grants: Tuple[Tuple[str, str], ...] = ()  # (tenant_id, space_id|"*")


def _parse_grants(payload: object) -> Tuple[Tuple[str, str], ...]:
    if payload is None:
        return ()
    raw = payload
    if not isinstance(raw, list):
        return ()
    out: List[Tuple[str, str]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        tenant_id = str(item.get("tenant_id") or "").strip()
        space_id = str(item.get("space_id") or "*").strip() or "*"
        if not tenant_id:
            continue
        out.append((tenant_id, space_id))
    return tuple(out)


class RegistryError(ValueError):
    pass


def _load_yaml(path: str) -> dict:
    p = Path(path).expanduser()
    if not p.exists():
        raise RegistryError(f"registry config not found: {path}")
    try:
        import yaml  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RegistryError("missing dependency: pyyaml") from exc
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise RegistryError(f"invalid registry yaml: {path}")
    return raw


def _default_namespaces_path() -> str:
    return os.getenv("KB_NAMESPACE_CONFIG", "./configs/namespaces.yaml") or "./configs/namespaces.yaml"


def _default_datasets_path() -> str:
    return os.getenv("KB_DATASETS_CONFIG", "./configs/datasets.yaml") or "./configs/datasets.yaml"


def _normalize_status(value: object) -> str:
    raw = str(value or "").strip().lower()
    return raw or "active"


def load_registry(
    *,
    namespaces_path: Optional[str] = None,
    datasets_path: Optional[str] = None,
) -> Tuple[Dict[str, NamespaceDef], Dict[str, DatasetDef]]:
    ns_path = namespaces_path or _default_namespaces_path()
    ds_path = datasets_path or _default_datasets_path()

    ns_raw = _load_yaml(ns_path)
    ds_raw = _load_yaml(ds_path)

    namespaces: Dict[str, NamespaceDef] = {}
    for item in (ns_raw.get("namespaces") or []):
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        if not name:
            continue
        namespaces[name] = NamespaceDef(name=name, description=str(item.get("description") or "").strip())

    datasets: Dict[str, DatasetDef] = {}
    for item in (ds_raw.get("datasets") or []):
        if not isinstance(item, dict):
            continue
        dataset_id = str(item.get("dataset_id") or "").strip()
        namespace = str(item.get("namespace") or "").strip()
        if not (dataset_id and namespace):
            continue
        datasets[dataset_id] = DatasetDef(
            dataset_id=dataset_id,
            namespace=namespace,
            title=str(item.get("title") or "").strip(),
            source_uri=str(item.get("source_uri") or "").strip(),
            status=_normalize_status(item.get("status")),
            grants=_parse_grants(item.get("grants")),
        )

    return namespaces, datasets


_cache: Optional[Tuple[Dict[str, NamespaceDef], Dict[str, DatasetDef]]] = None
_cache_key: Optional[Tuple[str, str]] = None


def get_registry_cached() -> Tuple[Dict[str, NamespaceDef], Dict[str, DatasetDef]]:
    global _cache, _cache_key
    ns_path = _default_namespaces_path()
    ds_path = _default_datasets_path()
    key = (ns_path, ds_path)
    if _cache is not None and _cache_key == key:
        return _cache
    _cache = load_registry(namespaces_path=ns_path, datasets_path=ds_path)
    _cache_key = key
    return _cache


def validate_dataset_ids(dataset_ids: Set[str]) -> Dict[str, DatasetDef]:
    namespaces, datasets = get_registry_cached()
    out: Dict[str, DatasetDef] = {}
    missing: Set[str] = set()
    inactive: Set[str] = set()
    bad_namespace: Set[str] = set()
    for ds in sorted(dataset_ids):
        d = datasets.get(ds)
        if not d:
            missing.add(ds)
            continue
        if d.namespace not in namespaces:
            bad_namespace.add(ds)
            continue
        if d.status != "active":
            inactive.add(ds)
            continue
        out[ds] = d
    if missing or inactive or bad_namespace:
        parts = []
        if missing:
            parts.append(f"unknown_datasets={sorted(missing)}")
        if bad_namespace:
            parts.append(f"invalid_namespace_datasets={sorted(bad_namespace)}")
        if inactive:
            parts.append(f"inactive_datasets={sorted(inactive)}")
        raise RegistryError("dataset validation failed: " + ", ".join(parts))
    return out


def enforce_dataset_acl(
    *,
    datasets: Dict[str, DatasetDef],
    tenant_id: str,
    space_id: str,
) -> None:
    """服务端强制 ACL：如果 dataset 配置了 grants，则必须匹配 tenant/space。"""

    denied: List[str] = []
    for ds_id, ds in datasets.items():
        if not ds.grants:
            continue
        if not tenant_id:
            denied.append(ds_id)
            continue
        allowed = False
        for t, s in ds.grants:
            if t != tenant_id:
                continue
            if s == "*" or (space_id and s == space_id):
                allowed = True
                break
        if not allowed:
            denied.append(ds_id)
    if denied:
        raise RegistryError(f"dataset acl denied: {sorted(denied)}")


def get_mcp_dataset_id() -> str:
    return (os.getenv("KB_OM_MCP_DATASET_ID", "ds_om_metadata_v1") or "ds_om_metadata_v1").strip()

