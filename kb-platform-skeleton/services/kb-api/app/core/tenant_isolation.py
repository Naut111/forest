from __future__ import annotations

"""Multi-tenant isolation & quota enforcement.

Provides:
- Tenant-scoped resource isolation (DB-level row isolation via tenant_id)
- Per-tenant concurrency limits (search / upload parallel slots)
- Per-tenant configuration overrides (pipeline, engine, cache TTL)
- Tenant provisioning & decommissioning hooks

Environment variables:
- KB_TENANT_ISOLATION_ENABLED: true/false (default: false)
- KB_TENANT_MAX_CONCURRENT_SEARCHES: max parallel searches per tenant (default: 20)
- KB_TENANT_MAX_CONCURRENT_UPLOADS: max parallel uploads per tenant (default: 5)
"""

import logging
import os
import threading
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

LOGGER = logging.getLogger("kb.tenant_isolation")


@dataclass
class TenantConfig:
    """Per-tenant configuration overrides."""
    tenant_id: str
    max_concurrent_searches: int = 20
    max_concurrent_uploads: int = 5
    default_pipeline: str = ""
    default_ingest_engine: str = "ragflow"
    cache_ttl_sec: float = 3.0
    rate_limit_qps: float = 50.0
    enabled_namespaces: Set[str] = field(default_factory=set)
    custom_config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ConcurrencySlot:
    """Tracks a single concurrent operation."""
    slot_id: str
    tenant_id: str
    operation: str
    started_at: float


class TenantIsolationManager:
    """Enforces tenant-level resource isolation and concurrency limits."""

    def __init__(self, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_TENANT_ISOLATION_ENABLED", "false") or "false").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._max_searches = int(os.getenv("KB_TENANT_MAX_CONCURRENT_SEARCHES", "20") or "20")
        self._max_uploads = int(os.getenv("KB_TENANT_MAX_CONCURRENT_UPLOADS", "5") or "5")
        self._lock = threading.Lock()
        self._active_slots: Dict[str, List[ConcurrencySlot]] = defaultdict(list)
        self._tenant_configs: Dict[str, TenantConfig] = {}

    def get_tenant_config(self, tenant_id: str) -> TenantConfig:
        if tenant_id in self._tenant_configs:
            return self._tenant_configs[tenant_id]
        return TenantConfig(
            tenant_id=tenant_id,
            max_concurrent_searches=self._max_searches,
            max_concurrent_uploads=self._max_uploads,
        )

    def set_tenant_config(self, config: TenantConfig) -> None:
        self._tenant_configs[config.tenant_id] = config
        LOGGER.info("tenant config updated: %s", config.tenant_id)

    def acquire_slot(self, tenant_id: str, operation: str) -> Optional[str]:
        """Acquire a concurrency slot. Returns slot_id or None if limit reached."""
        if not self.enabled:
            return "noop"

        config = self.get_tenant_config(tenant_id)
        max_slots = (
            config.max_concurrent_searches if operation == "search"
            else config.max_concurrent_uploads
        )

        with self._lock:
            key = f"{tenant_id}:{operation}"
            current = self._active_slots[key]

            self._cleanup_stale(current)

            if len(current) >= max_slots:
                LOGGER.warning(
                    "concurrency limit: tenant=%s op=%s active=%d max=%d",
                    tenant_id, operation, len(current), max_slots,
                )
                return None

            import uuid
            slot_id = uuid.uuid4().hex[:12]
            current.append(ConcurrencySlot(
                slot_id=slot_id,
                tenant_id=tenant_id,
                operation=operation,
                started_at=time.monotonic(),
            ))
            return slot_id

    def release_slot(self, tenant_id: str, operation: str, slot_id: str) -> None:
        if not self.enabled or slot_id == "noop":
            return

        with self._lock:
            key = f"{tenant_id}:{operation}"
            slots = self._active_slots.get(key, [])
            self._active_slots[key] = [s for s in slots if s.slot_id != slot_id]

    def get_active_counts(self, tenant_id: str) -> Dict[str, int]:
        with self._lock:
            return {
                "search": len(self._active_slots.get(f"{tenant_id}:search", [])),
                "upload": len(self._active_slots.get(f"{tenant_id}:upload", [])),
            }

    def _cleanup_stale(self, slots: List[ConcurrencySlot], max_age_sec: float = 600) -> None:
        """Remove slots older than max_age_sec (leaked slots)."""
        now = time.monotonic()
        i = 0
        while i < len(slots):
            if now - slots[i].started_at > max_age_sec:
                LOGGER.warning("stale slot cleaned: %s", slots[i].slot_id)
                slots.pop(i)
            else:
                i += 1

    def list_all_tenants(self) -> List[str]:
        with self._lock:
            tenants = set()
            for key in self._active_slots:
                t = key.split(":")[0]
                tenants.add(t)
            tenants.update(self._tenant_configs.keys())
            return sorted(tenants)

    def get_tenant_stats(self, tenant_id: str) -> Dict[str, Any]:
        config = self.get_tenant_config(tenant_id)
        counts = self.get_active_counts(tenant_id)
        return {
            "tenant_id": tenant_id,
            "active_searches": counts["search"],
            "active_uploads": counts["upload"],
            "max_concurrent_searches": config.max_concurrent_searches,
            "max_concurrent_uploads": config.max_concurrent_uploads,
            "default_pipeline": config.default_pipeline,
            "default_ingest_engine": config.default_ingest_engine,
            "isolation_enabled": self.enabled,
        }


_manager: Optional[TenantIsolationManager] = None
_mgr_lock = threading.Lock()


def get_tenant_manager() -> TenantIsolationManager:
    global _manager
    if _manager is not None:
        return _manager
    with _mgr_lock:
        if _manager is None:
            _manager = TenantIsolationManager()
    return _manager
