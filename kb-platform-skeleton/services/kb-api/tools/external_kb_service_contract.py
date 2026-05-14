from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field


class ExternalSearchReturn(BaseModel):
    include_quote: bool | None = None
    include_title: bool | None = None
    include_uri: bool | None = None
    max_quote_chars: int | None = None


class ExternalSearchRequest(BaseModel):
    """External KB service contract (POST /v1/search) used by grid-platform-mcp kb.search proxy."""

    model_config = ConfigDict(populate_by_name=True)

    query: str = Field(..., min_length=1)
    kb_namespace: str = Field(..., min_length=1)
    dataset_ids: List[str] = Field(default_factory=list)
    topk: int = Field(5, ge=1)
    min_score: float = Field(0.65, ge=0, le=1)
    filters: Optional[Dict[str, str]] = None
    return_: Optional[ExternalSearchReturn] = Field(default=None, alias="return")

    # Backward compatibility (if caller doesn't send `return`)
    include_quote: Optional[bool] = None
    quote_max_chars: Optional[int] = None


def _default_dataset_ids_for_namespace(kb_namespace: str) -> List[str]:
    ns = (kb_namespace or "").strip()
    if ns == "kb.platform_common":
        return ["ds_platform_common_v1"]
    if ns == "kb.digital_economy":
        return ["ds_digital_economy_v1"]
    if ns == "om.metadata":
        return ["ds_om_metadata_v1"]
    return []


KB_API_BASE_URL = (os.getenv("KB_API_BASE_URL") or "http://127.0.0.1:18080").rstrip("/")

app = FastAPI(title="External KB Contract Adapter", version="0.1.0")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/search")
def v1_search(req: ExternalSearchRequest) -> Any:
    dataset_ids = [x.strip() for x in (req.dataset_ids or []) if x and x.strip()]
    if not dataset_ids:
        dataset_ids = _default_dataset_ids_for_namespace(req.kb_namespace)
    if not dataset_ids:
        raise HTTPException(status_code=400, detail=f"unknown kb_namespace={req.kb_namespace!r}; provide dataset_ids")

    include_quote = bool(req.include_quote) if req.include_quote is not None else False
    quote_max_chars = int(req.quote_max_chars) if req.quote_max_chars is not None else 120
    if req.return_ is not None:
        if req.return_.include_quote is not None:
            include_quote = bool(req.return_.include_quote)
        if req.return_.max_quote_chars is not None:
            quote_max_chars = int(req.return_.max_quote_chars)

    payload = {
        "query": req.query,
        "dataset_ids": dataset_ids,
        "sources": ["ragflow"],
        "topk": req.topk,
        "min_score": req.min_score,
        "include_quote": include_quote,
        "quote_max_chars": quote_max_chars,
        "attribute_filters": req.filters or None,
    }

    try:
        resp = requests.post(
            f"{KB_API_BASE_URL}/kb/search",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"upstream kb-api request failed: {exc}") from exc

    if resp.status_code >= 400:
        body = (resp.text or "")[:2000]
        raise HTTPException(status_code=502, detail=f"upstream kb-api error: status={resp.status_code} body={body}")

    try:
        return resp.json()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"upstream kb-api returned non-json: {exc}") from exc

