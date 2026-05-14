# Ragflow 接入说明

本文档说明 Ragflow 接入边界、所需 API、输入/输出与在 KB 中的角色。

## 1. 目标与边界

- 目标：负责**文档解析、切块、向量化与召回**，作为非结构化知识检索引擎。
- 边界：KB 本地只保存原始文件与元数据；切块与检索质量由 Ragflow 侧配置保障。

## 2. 必要配置

- `RAGFLOW_BASE_URL`：服务地址
- `RAGFLOW_TOKEN`：访问令牌（优先使用 token）
- `RAGFLOW_DATASET_MAP_PATH`：KB dataset → Ragflow dataset 映射
- `RAGFLOW_SEARCH_URL_TEMPLATE`：默认 `/api/v1/retrieval`

## 3. 核心 API（用途 / 输入 / 输出）

### 3.1 列出数据集

- **API**：`GET /api/v1/datasets`
- **用途**：初始化或核验 dataset 映射
- **输入**：Header `Authorization: Bearer <token>`
- **输出**：`data[]`（含 `id`、`name`、`embedding_model` 等）

### 3.2 上传文档

- **API**：`POST /api/v1/datasets/{dataset_id}/documents`
- **用途**：把本地文件上传到 Ragflow
- **输入**：`multipart/form-data`，字段 `file`
- **输出**：`data[]`（含 `document_id`、`name`、`run` 状态）

## 3.2.1 Worker 入库建议

- Worker 使用 `dataset_id` 决定目标 Ragflow dataset
- 可配置轮询参数：`RAGFLOW_INGEST_POLL_INTERVAL_SEC` / `RAGFLOW_INGEST_POLL_MAX_ATTEMPTS`

### 3.3 触发解析/切块

- **API**：`POST /api/v1/datasets/{dataset_id}/chunks`
- **用途**：对指定文档启动解析与切块（视 Ragflow 配置，可能上传即自动解析）
- **输入**：`{ "document_ids": ["..."] }`
- **输出**：`code=0` 表示已接受任务

### 3.4 查询文档状态

- **API**：`GET /api/v1/datasets/{dataset_id}/documents?...`
- **用途**：轮询/查看解析状态（`run`）
- **输入**：可选过滤参数 `run`、`keywords`、`page` 等
- **输出**：`data.docs[]`（含 `run`/`progress`/`chunk_count`）

### 3.5 文档检索（召回）

- **API**：`POST /api/v1/retrieval`
- **用途**：召回 chunks（主检索接口）
- **输入**（常用）：
  - `question`: 查询文本
  - `dataset_ids`: 数据集 ID 列表
  - `top_k`: 向量检索候选数
  - `similarity_threshold`: 最小相似度
  - `page` / `page_size`
  - `highlight`: 是否返回高亮
- **输出**：
  - `data.chunks[]`（含 `content`、`similarity`、`document_id`、`dataset_id`）
  - `data.doc_aggs[]`（文档聚合统计）

### 3.6 删除文档

- **API**：`DELETE /api/v1/datasets/{dataset_id}/documents`
- **用途**：删除 Ragflow 内文档
- **输入**：`{ "ids": ["document_id"] }`
- **输出**：`code=0`

## 4. KB 侧输出映射

Ragflow 原始 chunk 映射为 `SearchItem`：

- `doc_id`：优先 `document_id/doc_id`，为空时 hash 兜底
- `chunk_id`：优先 `id/chunk_id`，为空时 hash 兜底
- `score`：来自 `similarity/score` 或 `distance` 归一化
- `quote`：来自 `content`（按 `quote_max_chars` 截断）

## 5. 质量保障（简要）

- 切块质量：由 Ragflow dataset 配置（`chunk_method` / `parser_config`）
- 召回质量：通过 `top_k`、`similarity_threshold` 与评测集回归保障
