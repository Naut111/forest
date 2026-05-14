from __future__ import annotations

"""KB MCP Server（对外协议封装）。

职责：
- 对外暴露 MCP JSON-RPC 入口（tools/list、tools/call）
- 将 kb.search 请求转为内部 SearchRequest 并复用检索编排

生产化要点：
- 需做鉴权、限流、超时控制与审计日志

TODO：
- 引入 MCP 标准错误码与更严格的参数校验
- 多租户鉴权与权限边界校验
- 召回评测标记透传与审计日志
"""

import logging
from typing import Any, Dict, Optional

from fastapi import APIRouter, Body
from pydantic import ValidationError

from ..core.error_codes import (
    KBACLError,
    KBBackpressureError,
    KBErrorBase,
    KBUpstreamError,
    KBUpstreamTimeout,
    KBValidationError,
)
from ..core.models import SearchRequest
from ..core.search_service import run_search

LOGGER = logging.getLogger("kb.mcp")

router = APIRouter()

_KB_ERROR_TO_JSONRPC: Dict[type, int] = {
    KBValidationError: -32602,
    KBACLError: -32600,
    KBBackpressureError: -32000,
    KBUpstreamError: -32000,
    KBUpstreamTimeout: -32000,
}


def _jsonrpc_error(req_id: Optional[Any], code: int, message: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    payload: Dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        payload["data"] = data
    return {"jsonrpc": "2.0", "id": req_id, "error": payload}


@router.post("/mcp")
def handle_mcp(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    method = payload.get("method")
    req_id = payload.get("id")
    params = payload.get("params") or {}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "kb.search",
                        "description": "KB 统一检索入口",
                        "inputSchema": {
                            "type": "object",
                            "required": ["query", "dataset_ids", "sources"],
                            "properties": {
                                "query": {"type": "string"},
                                "dataset_ids": {"type": "array", "items": {"type": "string"}},
                                "sources": {"type": "array", "items": {"type": "string"}},
                                "topk": {"type": "integer", "minimum": 1, "default": 5},
                                "min_score": {"type": "number", "minimum": 0, "maximum": 1, "default": 0.2},
                                "include_quote": {"type": "boolean", "default": False},
                                "quote_max_chars": {"type": "integer", "minimum": 20, "default": 120},
                                "attribute_filters": {
                                    "type": "object",
                                    "additionalProperties": {"type": "string"},
                                },
                            },
                        },
                    }
                ]
            },
        }

    if method != "tools/call":
        return _jsonrpc_error(req_id, -32601, "method not found")

    tool_name = params.get("name")
    arguments = params.get("arguments") or {}
    if tool_name != "kb.search":
        return _jsonrpc_error(req_id, -32601, "tool not found")

    try:
        req = SearchRequest(**arguments)
    except ValidationError as exc:
        return _jsonrpc_error(req_id, -32602, "invalid params", {"details": exc.errors()})

    try:
        result = run_search(req)
        return {"jsonrpc": "2.0", "id": req_id, "result": result.model_dump()}
    except KBErrorBase as exc:
        jsonrpc_code = _KB_ERROR_TO_JSONRPC.get(type(exc), -32000)
        LOGGER.warning("mcp search KB error: kind=%s msg=%s", exc.kind, exc.message)
        return _jsonrpc_error(req_id, jsonrpc_code, exc.message, exc.to_response())
    except ValueError as exc:
        return _jsonrpc_error(req_id, -32602, str(exc))
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning("mcp search failed: %s", exc)
        return _jsonrpc_error(req_id, -32000, "server error")
