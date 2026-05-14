from __future__ import annotations

"""农业知识库检索 API。

职责：
- 提供农业知识库的检索接口
- 调用 RAGFlow Chat API 进行语义理解，生成可读回答
- 返回检索结果
"""

import logging
import re
from typing import Any, Dict, List, Optional

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..adapters.ragflow import RagflowClient, load_config, load_dataset_map, extract_items, _find_first, DOC_ID_KEYS, CHUNK_ID_KEYS, TITLE_KEYS, QUOTE_KEYS, SCORE_KEYS

LOGGER = logging.getLogger("kb.api.agriculture.search")

router = APIRouter()

# 农业知识库配置
AGRICULTURE_DATASET_ID = "6ca1944549b911f19c9c3269c456cc69"
AGRICULTURE_KB_NAMESPACE = "agriculture"
AGRICULTURE_CHAT_ID = "ddb267b34a8811f1871d3269c456cc69"


class AgricultureSearchRequest(BaseModel):
    """农业检索请求"""
    query: str = Field(..., min_length=1, description="检索查询")
    topk: int = Field(5, ge=1, le=50, description="返回结果数量")
    min_score: float = Field(0.1, ge=0, le=1, description="最小相似度分数")


class AgricultureSearchItem(BaseModel):
    """农业检索结果项"""
    dataset_id: str
    doc_id: str
    chunk_id: str
    score: float
    title: Optional[str] = None
    quote: Optional[str] = None
    chunk_content: Optional[str] = None
    document_name: Optional[str] = None


class AgricultureSearchResponse(BaseModel):
    """农业检索响应"""
    success: bool = True
    query: str
    answer: str = ""
    total: int = 0
    items: List[AgricultureSearchItem] = Field(default_factory=list)
    error: str = ""


def _call_ragflow_chat(config, query: str) -> str:
    """调用 RAGFlow Chat API 生成语义回答
    
    Args:
        config: RAGFlow 配置
        query: 用户查询
        
    Returns:
        语义识别后的可读回答
    """
    url = f"{config.base_url}/api/v1/chats_openai/{AGRICULTURE_CHAT_ID}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {config.token}"
    }
    
    payload = {
        "model": "qwen",
        "messages": [
            {
                "role": "user",
                "content": query
            }
        ],
        "stream": False,
        "temperature": 0.3,
        "max_tokens": 4000
    }
    
    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    
    result = response.json()
    answer = result.get('choices', [{}])[0].get('message', {}).get('content', '')
    
    return answer


@router.post("/agriculture:search", response_model=AgricultureSearchResponse)
async def search_agriculture_knowledge(request: AgricultureSearchRequest):
    """检索农业知识库
    
    使用 RAGFlow Chat API 进行语义理解，基于农业知识库生成可读回答。
    
    Args:
        request: 检索请求，包含查询语句等参数
        
    Returns:
        检索结果，包含语义回答和相关文档片段
        
    Example:
        ```python
        import requests
        
        response = requests.post(
            "http://localhost:18080/api/kb/agriculture:search",
            json={
                "query": "水稻稻瘟病的防治方法",
                "topk": 5,
                "min_score": 0.2
            }
        )
        result = response.json()
        print(result["answer"])
        ```
    """
    try:
        config = load_config()
        client = RagflowClient(config)
        
        # 1. 调用 RAGFlow Chat API 生成语义回答
        answer = ""
        try:
            answer = _call_ragflow_chat(config, request.query)
            LOGGER.info("RAGFlow Chat 回答长度：%d 字符", len(answer))
        except Exception as chat_error:
            LOGGER.warning("Chat API 调用失败，回退到向量检索：%s", chat_error)
        
        # 2. 调用 RAGFlow 向量检索获取相关文档片段
        raw_result = client.retrieval(
            dataset_ids=[AGRICULTURE_DATASET_ID],
            query=request.query,
            topk=request.topk,
            min_score=request.min_score,
            include_quote=True,
            quote_max_chars=500,
        )
        
        # 3. 解析检索结果
        items = []
        for item in raw_result:
            doc_id = _find_first(item, DOC_ID_KEYS) or ""
            chunk_id = _find_first(item, CHUNK_ID_KEYS) or ""
            document_name = _find_first(item, TITLE_KEYS)
            chunk_content = _find_first(item, QUOTE_KEYS)
            score_raw = _find_first(item, SCORE_KEYS)
            score = float(score_raw) if score_raw is not None else 0.0
            
            search_item = AgricultureSearchItem(
                dataset_id=AGRICULTURE_DATASET_ID,
                doc_id=str(doc_id),
                chunk_id=str(chunk_id),
                score=score,
                title=item.get("title"),
                quote=chunk_content,
                chunk_content=chunk_content,
                document_name=document_name,
            )
            items.append(search_item)
        
        return AgricultureSearchResponse(
            success=True,
            query=request.query,
            answer=answer,
            total=len(items),
            items=items,
            error="",
        )
        
    except requests.exceptions.Timeout as e:
        LOGGER.error("RAGFlow 检索超时：%s", e)
        raise HTTPException(status_code=504, detail=f"检索超时：{str(e)}")
    except requests.exceptions.RequestException as e:
        LOGGER.error("RAGFlow 检索失败：%s", e)
        raise HTTPException(status_code=502, detail=f"检索失败：{str(e)}")
    except Exception as e:
        LOGGER.exception("农业检索异常")
        raise HTTPException(status_code=500, detail=f"检索异常：{str(e)}")


@router.get("/agriculture:datasets")
async def list_agriculture_datasets():
    """获取农业知识库数据集信息
    
    Returns:
        农业知识库配置信息
    """
    return {
        "success": True,
        "datasets": [
            {
                "dataset_id": AGRICULTURE_DATASET_ID,
                "kb_namespace": AGRICULTURE_KB_NAMESPACE,
                "name": "农业知识库",
                "description": "农业系统数据知识库",
            }
        ],
    }
