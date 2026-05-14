from __future__ import annotations

"""服务配置加载与规范化。

职责：
- 从 .env 文件 + 环境变量构建 MCP 与服务运行配置
- .env 文件不会覆盖已存在的环境变量（export 优先级更高）

加载顺序（优先级从高到低）：
1. 系统环境变量 / export
2. .env 文件（项目根目录或 KB_ENV_FILE 指定路径）
3. 代码中的默认值
"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    _env_file = os.getenv("KB_ENV_FILE", "")
    if _env_file and Path(_env_file).is_file():
        load_dotenv(_env_file, override=False)
    else:
        _config_path = Path(__file__).resolve()
        _candidates = [
            _config_path.parents[2] / ".env",   # services/kb-api/.env
            Path.cwd() / ".env",
        ]
        if len(_config_path.parents) > 4:
            _candidates.insert(1, _config_path.parents[4] / ".env")  # kb-platform-skeleton/.env
        for candidate in _candidates:
            if candidate.is_file():
                load_dotenv(candidate, override=False)
                break
except ImportError:
    pass
from dataclasses import dataclass


def _env_bool(value: str, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class McpConfig:
    base_url: str
    auth_token: str
    auth_prefix: str
    timeout_sec: float
    max_concurrency: int
    fields: str
    enrich_details: bool
    enrich_lineage: bool
    enrich_limit: int
    lineage_upstream_depth: int
    lineage_downstream_depth: int
    score_base: float
    score_decay: float


@dataclass(frozen=True)
class ServiceConfig:
    log_level: str
    mcp: McpConfig


def load_config() -> ServiceConfig:
    default_fields = ",".join(
        [
            "columns",
            "schemaDefinition",
            "queries",
            "upstreamLineage",
            "entityRelationship",
            "messageSchema",
            "partitions",
            "replicationFactor",
            "charts",
            "dataModels",
            "project",
            "createdAt",
            "updatedAt",
            "changeDescription",
            "extension",
            "domain",
            "dataProducts",
            "lifeCycle",
            "sourceHash",
        ]
    )
    mcp_fields = os.getenv("MCP_FIELDS") or default_fields
    mcp_config = McpConfig(
        base_url=(os.getenv("MCP_BASE_URL", "http://127.0.0.1:8585") or "").rstrip("/"),
        auth_token=os.getenv("MCP_AUTH_TOKEN", "") or "",
        auth_prefix=os.getenv("MCP_AUTH_PREFIX", "Bearer") or "",
        timeout_sec=float(os.getenv("MCP_TIMEOUT_SEC", "15") or "15"),
        max_concurrency=int(os.getenv("MCP_MAX_CONCURRENCY", "4") or "4"),
        fields=mcp_fields,
        enrich_details=_env_bool(os.getenv("MCP_ENRICH_DETAILS"), True),
        enrich_lineage=_env_bool(os.getenv("MCP_ENRICH_LINEAGE"), True),
        enrich_limit=int(os.getenv("MCP_ENRICH_LIMIT", "3") or "3"),
        lineage_upstream_depth=int(os.getenv("MCP_LINEAGE_UPSTREAM_DEPTH", "1") or "1"),
        lineage_downstream_depth=int(os.getenv("MCP_LINEAGE_DOWNSTREAM_DEPTH", "1") or "1"),
        score_base=float(os.getenv("MCP_SCORE_BASE", "0.85") or "0.85"),
        score_decay=float(os.getenv("MCP_SCORE_DECAY", "0.02") or "0.02"),
    )
    return ServiceConfig(log_level=os.getenv("KB_LOG_LEVEL", "info"), mcp=mcp_config)
