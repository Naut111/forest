from __future__ import annotations

"""API 数据模型（Pydantic）。

职责：
- 定义请求/响应结构，统一 SearchItem 与 meta 结构

生产化要点：
- 补齐字段校验、示例与版本兼容策略

TODO：
- 增加校验错误描述与 OpenAPI 示例
- 多租户字段与权限上下文（tenant/space/role）扩展
- 删除合规字段（软删状态/可见性）
- 召回评测字段（query_id/experiment_id/ab_tag）
"""

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

SourceType = Literal["ragflow", "mcp", "ultrarag"]


class ConversationTurn(BaseModel):
    """A single turn in conversation history."""
    role: str = Field(..., description="user or assistant")
    content: str = Field(..., min_length=1)


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    dataset_ids: List[str] = Field(..., min_length=1)
    sources: List[SourceType] = Field(..., min_length=1)
    topk: int = Field(5, ge=1)
    min_score: float = Field(0.2, ge=0, le=1)
    include_quote: bool = False
    quote_max_chars: int = Field(120, ge=20)
    attribute_filters: Optional[Dict[str, str]] = None
    conversation_history: Optional[List[ConversationTurn]] = None


class SearchItem(BaseModel):
    source: SourceType
    kb_namespace: str
    dataset_id: str
    doc_id: str
    chunk_id: str
    score: float
    title: Optional[str] = None
    uri: Optional[str] = None
    quote: Optional[str] = None
    hash: Optional[str] = None
    entity_type: Optional[str] = None
    fqn: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None


class SearchResponse(BaseModel):
    items: List[SearchItem] = Field(default_factory=list)
    error: str = ""
    meta: Optional[Dict[str, Any]] = None
