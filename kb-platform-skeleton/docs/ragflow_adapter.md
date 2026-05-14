# RAGFlow 适配方案

本方案用于将 RAGFlow 作为 KB 检索后端，通过适配层对齐 `kb.search` 契约。

实现位置（骨架）：
- `services/kb-api/app/adapters/ragflow.py`

## 目标

- 对外保持 `kb.search` 接口不变
- 通过适配层将 `dataset_ids` 映射到 RAGFlow 的数据集/知识库
- 返回字段补齐 `doc_id / chunk_id / uri / score`

## 适配层职责

1. **输入校验**：确保 `query` 与 `dataset_ids` 合法
2. **过滤**：严格按 `dataset_ids` 过滤（不可越权）
3. **调用 RAGFlow**：传递 query 与检索参数
4. **字段映射**：将 RAGFlow 返回字段映射为 `kb.search` 结构
5. **输出修补**：缺失字段时生成稳定标识（hash）

## 映射关系（示例）

| kb.search 字段 | RAGFlow 字段（可能） | 说明 |
|---|---|---|
| `doc_id` | `document_id` / `doc_id` | 若缺失则 hash |
| `chunk_id` | `chunk_id` / `segment_id` | 若缺失则 hash |
| `title` | `title` / `document_name` | |
| `uri` | `source` / `url` | 可为空 |
| `quote` | `content` / `text` | 截断到 `quote_max_chars` |
| `score` | `score` | 若为相似度，需归一化到 0~1 |

> 字段名称以实际 RAGFlow 返回为准，适配层应容错（多个候选字段）。

## 配置

- 连接配置：`configs/ragflow.env.example`
- 数据集映射：`configs/ragflow_dataset_map.yaml`

### 连接配置（示例）
```
RAGFLOW_BASE_URL=http://127.0.0.1:32657
RAGFLOW_USER=your@email.com
RAGFLOW_PASSWORD=your_password
RAGFLOW_TOKEN=
RAGFLOW_TIMEOUT_SEC=15
RAGFLOW_DATASET_TIMEOUT_SEC=15
RAGFLOW_MAX_CONCURRENCY=4
RAGFLOW_VERIFY_TLS=true
RAGFLOW_DATASET_MAP_PATH=./configs/ragflow_dataset_map.yaml
RAGFLOW_SEARCH_URL_TEMPLATE=/api/v1/retrieval
RAGFLOW_SEARCH_QUERY_KEY=question
RAGFLOW_SEARCH_DATASET_IDS_KEY=dataset_ids
RAGFLOW_SEARCH_TOPK_KEY=top_k
RAGFLOW_SEARCH_MIN_SCORE_KEY=similarity_threshold
RAGFLOW_SEARCH_PAGE_KEY=page
RAGFLOW_SEARCH_PAGE_SIZE_KEY=page_size
RAGFLOW_SEARCH_KEYWORD_KEY=keyword
RAGFLOW_SEARCH_HIGHLIGHT_KEY=highlight
```

> 账号密码只允许放在环境变量或 Secret 管理中，**禁止提交到仓库**。

## 数据集映射示例

```yaml
version: 1
dataset_map:
  ds_platform_common_v1:
    ragflow_dataset_id: rf_ds_platform_common
    kb_namespace: kb.platform_common
  ds_digital_economy_v1:
    ragflow_dataset_id: rf_ds_digital_economy
    kb_namespace: kb.digital_economy
```

## 返回结构（必须）

```json
{
  "items": [
    {
      "source": "ragflow",
      "kb_namespace": "kb.digital_economy",
      "dataset_id": "ds_digital_economy_v1",
      "doc_id": "doc_xxx",
      "chunk_id": "chunk_xxx",
      "score": 0.82,
      "title": "xxx",
      "uri": "s3://bucket/path/doc.pdf#p=12",
      "quote": "..."
    }
  ],
  "error": ""
}
```

## 检索接口说明

官方文档推荐使用 `POST /api/v1/retrieval` 进行检索，
通过 `dataset_ids` 指定数据集，`question` 为查询文本。
详情参考 RAGFlow HTTP API 文档。[来源](https://ragflow.io/docs/http_api_reference)

