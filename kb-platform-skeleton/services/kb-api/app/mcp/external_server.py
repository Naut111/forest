from __future__ import annotations

"""KB as an MCP service provider — expose KB capabilities as MCP tools.

When enabled, the KB platform itself acts as an MCP server, allowing
external agents and systems to discover and invoke KB operations via
the Model Context Protocol.

Exposed tools:
- kb.search: Search across knowledge bases
- kb.upload: Upload a document to a knowledge base
- kb.file_status: Check the status of an uploaded file
- kb.list_datasets: List available datasets
- kb.feedback: Submit search feedback

Environment variables:
- KB_MCP_EXTERNAL_ENABLED: true/false (default: false)
- KB_MCP_EXTERNAL_NAME: server name (default: kb-platform)
- KB_MCP_EXTERNAL_VERSION: server version (default: 1.0.0)
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

LOGGER = logging.getLogger("kb.mcp.external")

router = APIRouter(tags=["mcp-external"])

_SERVER_NAME = os.getenv("KB_MCP_EXTERNAL_NAME", "kb-platform") or "kb-platform"
_SERVER_VERSION = os.getenv("KB_MCP_EXTERNAL_VERSION", "1.0.0") or "1.0.0"

_TOOL_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "kb.search",
        "description": "Search across knowledge bases. Returns ranked documents with citations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query text"},
                "kb_namespace": {"type": "string", "description": "Knowledge base namespace (e.g. kb.goa, kb.platform_common)"},
                "dataset_ids": {"type": "array", "items": {"type": "string"}, "description": "Specific dataset IDs to search"},
                "topk": {"type": "integer", "default": 5, "description": "Number of results to return"},
                "min_score": {"type": "number", "default": 0.2, "description": "Minimum relevance score"},
                "include_quote": {"type": "boolean", "default": True, "description": "Include text snippets"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "kb.list_datasets",
        "description": "List available datasets and their namespaces.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string", "description": "Filter by namespace"},
            },
        },
    },
    {
        "name": "kb.file_status",
        "description": "Check the ingestion status of an uploaded file.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file_id": {"type": "string", "description": "File ID to check"},
            },
            "required": ["file_id"],
        },
    },
    {
        "name": "kb.feedback",
        "description": "Submit feedback on search results quality.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "search_request_id": {"type": "string", "description": "Search request ID"},
                "rating": {"type": "string", "enum": ["up", "down", "neutral"], "description": "Rating"},
                "comment": {"type": "string", "description": "Optional comment"},
            },
            "required": ["rating"],
        },
    },
]


def _handle_initialize() -> Dict[str, Any]:
    return {
        "protocolVersion": "2024-11-05",
        "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": {"name": _SERVER_NAME, "version": _SERVER_VERSION},
    }


def _handle_tools_list() -> Dict[str, Any]:
    return {"tools": _TOOL_DEFINITIONS}


def _handle_tools_call(params: Dict[str, Any]) -> Dict[str, Any]:
    tool_name = params.get("name", "")
    arguments = params.get("arguments", {})

    if tool_name == "kb.search":
        return _call_search(arguments)
    elif tool_name == "kb.list_datasets":
        return _call_list_datasets(arguments)
    elif tool_name == "kb.file_status":
        return _call_file_status(arguments)
    elif tool_name == "kb.feedback":
        return _call_feedback(arguments)
    else:
        raise ValueError(f"unknown tool: {tool_name}")


def _call_search(args: Dict[str, Any]) -> Dict[str, Any]:
    from ..core.search_service import run_search
    from ..core.models import SearchRequest

    query = args.get("query", "")
    if not query:
        return {"content": [{"type": "text", "text": "error: query is required"}], "isError": True}

    dataset_ids = args.get("dataset_ids", [])
    if not dataset_ids and args.get("kb_namespace"):
        from ..core.registry import get_registry_cached
        _, datasets = get_registry_cached()
        ns = args["kb_namespace"]
        dataset_ids = [d.dataset_id for d in datasets.values() if d.namespace == ns and d.status == "active"]

    req = SearchRequest(
        query=query,
        dataset_ids=dataset_ids,
        sources=["ragflow"],
        topk=args.get("topk", 5),
        min_score=args.get("min_score", 0.2),
        include_quote=args.get("include_quote", True),
    )

    response = run_search(req)
    items = [item.model_dump() for item in response.items] if response.items else []
    result_text = json.dumps({
        "items_count": len(items),
        "items": items[:10],
        "error": response.error,
    }, ensure_ascii=False, default=str)

    return {"content": [{"type": "text", "text": result_text}]}


def _call_list_datasets(args: Dict[str, Any]) -> Dict[str, Any]:
    from ..core.registry import get_registry_cached
    _, datasets = get_registry_cached()

    ns_filter = args.get("namespace", "")
    result = []
    for ds in datasets.values():
        if ns_filter and ds.namespace != ns_filter:
            continue
        result.append({
            "dataset_id": ds.dataset_id,
            "namespace": ds.namespace,
            "title": ds.title,
            "status": ds.status,
        })

    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}


def _call_file_status(args: Dict[str, Any]) -> Dict[str, Any]:
    from ..metadata.repository import get_repository
    repo = get_repository()
    file_id = args.get("file_id", "")
    if not file_id:
        return {"content": [{"type": "text", "text": "error: file_id required"}], "isError": True}

    record = repo.get_file(file_id)
    if not record:
        return {"content": [{"type": "text", "text": f"file not found: {file_id}"}], "isError": True}

    versions = repo.list_file_versions(file_id)
    latest = max(versions, key=lambda v: v.version) if versions else None

    result = {
        "file_id": file_id,
        "original_name": record.original_name,
        "is_deleted": record.is_deleted,
        "latest_version": latest.version if latest else 0,
        "latest_status": latest.status if latest else "unknown",
        "lifecycle_status": latest.lifecycle_status if latest else "unknown",
    }
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}


def _call_feedback(args: Dict[str, Any]) -> Dict[str, Any]:
    from ..core.feedback import get_feedback_store
    store = get_feedback_store()
    fid = store.submit(
        rating=args.get("rating", "neutral"),
        search_request_id=args.get("search_request_id", ""),
        comment=args.get("comment", ""),
    )
    return {"content": [{"type": "text", "text": json.dumps({"feedback_id": fid, "status": "ok"})}]}


@router.post("/mcp/external")
async def handle_external_mcp(request: Request) -> JSONResponse:
    """JSON-RPC 2.0 endpoint for external MCP clients."""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(
            {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}},
            status_code=400,
        )

    req_id = body.get("id")
    method = body.get("method", "")
    params = body.get("params", {})

    try:
        if method == "initialize":
            result = _handle_initialize()
        elif method == "tools/list":
            result = _handle_tools_list()
        elif method == "tools/call":
            result = _handle_tools_call(params)
        elif method == "notifications/initialized":
            return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": {}})
        else:
            return JSONResponse({
                "jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32601, "message": f"method not found: {method}"},
            })

        return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": result})

    except Exception as exc:
        LOGGER.exception("external MCP error: %s", exc)
        return JSONResponse({
            "jsonrpc": "2.0", "id": req_id,
            "error": {"code": -32603, "message": str(exc)},
        })
