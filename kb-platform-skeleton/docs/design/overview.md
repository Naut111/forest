# KB 平台设计文档（Ragflow / UltraRAG + OpenMetadata MCP）

本文档用于设计阶段，描述工作流、整体架构、模块职责，以及 OpenMetadata MCP 的功能、架构、实现方式与调用方式。

## 1. 目标与范围

- 目标：提供可检索、可追溯、可审计的本地知识库能力
- 检索策略：Ragflow / UltraRAG（非结构化文档，可二选一或对比）+ OpenMetadata MCP（结构化元数据）并行检索
- 约束：`sources` 必传；严格按 `dataset_ids` 过滤；本地文件为事实来源

## 2. 架构总览

组件划分：

- **KB API（FastAPI）**：统一入口，编排检索流水线，合并结果
- **Ragflow Adapter**：文档检索适配层（dataset 映射、字段归一）
- **UltraRAG Adapter**：文档检索适配层（可选引擎/对比评测）
- **MCP Adapter**：元数据检索适配层（tools/call 调用）
- **File Manager（本地）**：本地存储（写入文件系统）、去重、冲突处理、路径清洗
- **Metadata DB**：文件/版本/任务/状态记录（事实来源）
- **Ingest Worker**：异步入库、重试与状态回写
- **Ragflow**：文档切块/向量化/检索
- **UltraRAG（可选）**：MCP 原生检索流水线（检索/评测/调参）
- **OpenMetadata + MCP**：企业元数据/血缘/术语能力

## 3. 工作流设计

### 3.1 上传与入库

1. 上传文件（支持 `tag_ids` / `attributes`）→ 计算 `sha256`（可选 `ingest_engine`）
2. 本地存储（写入文件系统，按 tenant/space + 时间分桶）
3. 记录元数据（文件、版本、状态、属性/标签）
4. 入队（DB 队列或 MQ）
5. Worker 根据 `ingest_engine` 调用 Ragflow / UltraRAG 上传/解析
6. 回写状态（READY/FAILED，可重试）
7. 失败重试：进入 `RETRYING` 并按退避策略重试
8. 死信处理：超过最大次数进入 `DEAD`，保留 `last_error`
9. 死信归档：写入 `ingest_job_deadletters`（用于审计/补偿）

**输出**：
- 本地：`files` + `file_versions` + `ingest_jobs` 记录
- Ragflow / UltraRAG：`datasetId` / `documentId` / 处理状态
- 属性更新：`POST /api/kb/files/{file_id}:set_attributes`（`merge | replace`）

### 3.2 检索（多通路并行）

1. 客户端调用 `POST /kb/search`，`sources` 必传
2. KB API 并行调用（按 `sources` 选择）：
   - Ragflow Adapter（文档检索）
   - UltraRAG Adapter（可选文档检索）
   - MCP Adapter（元数据检索）
3. 属性过滤（`attribute_filters`，向量侧 metadata 或本地索引兜底）
4. 结果合并、去重、排序、截断
5. 返回统一 `SearchItem` 列表

**输出**：
- `items[]`：统一结构（`source/kb_namespace/dataset_id/doc_id/chunk_id/score/...`）
- `meta`：检索汇总信息（ragflow/ultrarag/mcp/merge）

### 3.2.1 kb.search MCP 入口（必须）

> MCP 入口与 HTTP `/kb/search` **同语义**，仅传输协议不同。

请求示例（JSON-RPC 2.0）：

```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "method": "tools/call",
  "params": {
    "name": "kb.search",
    "arguments": {
      "query": "示例问题",
      "dataset_ids": ["ds_platform_common_v1"],
      "sources": ["ragflow", "mcp"],
      "topk": 5,
      "min_score": 0.65,
      "attribute_filters": { "region": "shanghai" },
      "include_quote": false,
      "quote_max_chars": 120
    }
  }
}
```

响应示例（返回 SearchResponse）：

```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "result": {
    "items": [
      {
        "source": "ragflow",
        "kb_namespace": "kb.platform_common",
        "dataset_id": "ds_platform_common_v1",
        "doc_id": "doc_xxx",
        "chunk_id": "chunk_xxx",
        "score": 0.82,
        "title": "文档标题",
        "uri": "s3://bucket/path/doc.pdf#p=12",
        "quote": "可选",
        "hash": "sha256:..."
      }
    ],
    "error": "",
    "meta": {
      "merge": {
        "elapsed_ms": 12,
        "sources": ["mcp", "ragflow"],
        "pre_merge_count": 8,
        "filtered_count": 6,
        "returned_count": 5,
        "error_count": 0
      }
    }
  }
}
```

### 3.3 删除/重入库

- 删除：标记软删 → Ragflow 删除文档 → 保留审计
- 重入库：重新入队 → Ragflow 重新解析

## 3.4 数据接入与解析细节

**数据接入**：
- 入口：`POST /api/kb/files:upload`（multipart）
- 头部：`X-Tenant-Id` / `X-Space-Id` / `X-User-Id`
- 冲突策略：`skip | overwrite | rename`
- 入库引擎：`ingest_engine = ragflow | ultrarag`（可选，默认 `KB_DEFAULT_INGEST_ENGINE`）
- 目标 dataset：`dataset_id`（可选，默认 `KB_DEFAULT_DATASET_ID`）
- 文件标签：`tag_ids`（逗号分隔）
- 文件属性：`attributes`（JSON 对象字符串）
- 属性更新：`POST /api/kb/files/{file_id}:set_attributes`

**解析流程**：
- Ragflow / UltraRAG 负责解析、切块、向量化、索引（由 `ingest_engine` 决定）
- 本地仅保存原始文件与元数据，Ragflow 结果作为派生索引

**解析输出**：
- Ragflow 文档状态：`INGESTING / READY / FAILED`
- 本地状态回写：`file_versions.status`

**接口 schema**：
- 对外定义：`docs/openapi.yaml`
- API 返回模型：`app/metadata/schemas.py`

### 3.5 入库重试/死信/告警（实现要点）

- **重试分类**：按 HTTP 状态码区分 `retry/fail-fast`
  - `KB_INGEST_RETRY_HTTP_CODES`：默认 `408,409,425,429,500,502,503,504`
  - `KB_INGEST_FATAL_HTTP_CODES`：默认 `400,401,403,404,422`
- **退避策略**：`KB_INGEST_MAX_ATTEMPTS` + 指数退避 + jitter
- **死信归档**：超出最大次数写入 `ingest_job_deadletters`
- **失败告警**：Webhook / Slack / Email（HTTP）

## 4. OpenMetadata MCP 设计

### 4.1 功能范围

- `search_metadata`：结构化资产检索
- `get_entity_details`：获取实体详情（字段、属性、标签等）
- `get_entity_lineage`：血缘与影响面（上下游）
- 可选 `patch_entity`：写回描述/标签/自定义属性

### 4.2 架构与调用方式

- MCP 端点：OpenMetadata 服务内置 `/mcp`
- 协议：JSON-RPC 2.0，`method = tools/call`
- 认证：HTTP Header 必须带 `Authorization`
- 前置条件：OpenMetadata 安装 `McpApplication`

调用示例（`search_metadata`）：

```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "method": "tools/call",
  "params": {
    "name": "search_metadata",
    "arguments": {
      "query": "订单表字段口径",
      "queryFilter": "{\"query\": {\"query_string\": {\"query\": \"订单表 字段 口径\"}}}",
      "size": 5,
      "fields": "columns,domain,dataProducts,owners,tags,extension",
      "Authorization": "Bearer <OM_TOKEN>"
    }
  }
}
```

### 4.2.1 重要澄清：MCP 的定位与检索语义

- **MCP 是协议/工具调用规范**，不是向量检索引擎
- MCP 的 `search_metadata` 更偏**字段/名称/描述**的结构化检索
- MCP 返回**结构化实体上下文**，不等同于 Ragflow 的语义相似度分

结论：
- Ragflow 负责**语义向量检索**
- MCP 负责**结构化元数据上下文查询**
- 两者的 score 语义不同，**融合排序需做归一化/权重策略**

### 4.3 返回结果映射

- `source = mcp`
- `doc_id = fullyQualifiedName`
- `chunk_id = entityType`
- `payload` 保留原始 MCP 结果，并可附加 `entity_details` / `entity_lineage`

### 4.4 内部如何调用 MCP（kb-api 内部）

1. 由 `kb-api` 的 `mcp-adapter` 组装 JSON-RPC 请求
2. 调用 `/mcp` 的 `tools/call`
3. 解析 `result.content[0].text` 并转为 JSON
4. 根据需要补充 `get_entity_details` / `get_entity_lineage`

补充文档：`docs/om_mcp_integration.md`
补充文档：`docs/om_mcp_adapter.md`

## 5. 文档检索引擎（Ragflow / UltraRAG）

- `dataset_id` 与 Ragflow dataset 映射（`ragflow_dataset_map.yaml`）
- 返回字段归一化（doc_id/chunk_id/score/quote 等）
- 失败隔离与超时控制

补充文档：`docs/ragflow_integration.md`

### 5.1 Ragflow Adapter 输出映射

**检索接口（默认）**：`POST /api/v1/retrieval`

**请求关键字段**：
- `question`：检索文本
- `dataset_ids`：Ragflow dataset 列表
- `page` / `page_size`：分页
- `top_k`：向量检索候选上限
- `similarity_threshold`：最小相似度
- `highlight`：是否返回高亮（仅在 payload 保留）

**响应关键字段（Ragflow 原始）**：
- `data.chunks[]`：核心命中片段
  - `id`：chunk id
  - `content`：正文
  - `document_id` / `document_name`
  - `dataset_id`
  - `similarity` / `vector_similarity` / `term_similarity`
  - `highlight`（可选）
- `data.doc_aggs[]`：文档聚合统计（可选）

**Adapter 输出（统一 SearchItem）**：
- `source = "ragflow"`
- `dataset_id`：使用 KB 侧 `dataset_id`（由 `ragflow_dataset_map.yaml` 映射得到）
- `doc_id`：优先使用 `document_id / doc_id / file_id`；为空时用 hash 兜底
- `chunk_id`：优先使用 `id / chunk_id / segment_id`；为空时用 hash 兜底
- `score`：优先 `score/similarity`；否则使用 `distance` 归一化
- `title`：优先 `document_name/name/title`
- `uri`：优先 `url/uri/source`
- `quote`：优先 `content/text/chunk/passage`（按 `quote_max_chars` 截断）
- `payload`：保留原始 Ragflow chunk（含 `highlight` 与 `doc_aggs` 来源信息）

**Ragflow 原始响应示例（截断）**：
```json
{
  "code": 0,
  "data": {
    "chunks": [
      {
        "id": "d78435d142bd5cf6",
        "content": "ragflow content ...",
        "document_id": "5c5999ec7be8...",
        "document_name": "1.txt",
        "dataset_id": "c7ee74067a2c...",
        "similarity": 0.96,
        "vector_similarity": 0.88,
        "term_similarity": 1.0,
        "highlight": "<em>ragflow</em> content"
      }
    ],
    "doc_aggs": [
      { "doc_id": "5c5999ec7be8...", "doc_name": "1.txt", "count": 1 }
    ]
  }
}
```

**Adapter 输出示例（SearchItem）**：
```json
{
  "source": "ragflow",
  "kb_namespace": "kb.platform_common",
  "dataset_id": "ds_platform_common_v1",
  "doc_id": "5c5999ec7be8...",
  "chunk_id": "d78435d142bd5cf6",
  "score": 0.96,
  "title": "1.txt",
  "quote": "ragflow content ...",
  "payload": { "document_id": "5c5999ec7be8...", "dataset_id": "c7ee74067a2c..." }
}
```

### 5.2 UltraRAG 设计要点（可选引擎）

- 作为可选检索引擎，与 Ragflow 并行或替代
- 通过 `ultrarag_adapter` 统一输出 `SearchItem`
- 作为评测/调参与对比基线更具优势（MCP 原生）

**建议接入方式**：
- `kb-api` 通过 `ULTRARAG_BASE_URL + ULTRARAG_SEARCH_PATH` 调用（本地 retriever 为 `/search`）
- 可选 `ULTRARAG_MODE=mcp` 使用 MCP `tools/call`
- 通过 `ULTRARAG_ENABLED` 控制是否启用
- `dataset_id` 可按 `ultrarag_dataset_map.yaml` 进行映射
- `sources` 选择 `ultrarag` 即走 UltraRAG 适配器

**输出映射（统一 SearchItem）**：
- `source = "ultrarag"`
- `dataset_id`：使用 KB 侧 `dataset_id`
- `doc_id/chunk_id/score/quote/title/uri` 通过字段归一化提取

补充文档：`docs/ultrarag_integration.md`

### 5.3 切块与召回质量保障

**结论**：切块与召回由 Ragflow 负责，我们通过“配置 + 验证 + 监控”保证质量。

**切块质量策略**（Ragflow 侧配置）：
- dataset 创建时指定 `chunk_method` / `parser_config`（或使用 pipeline 的 `parse_type + pipeline_id`）
- 关键参数：`chunk_token_num`、`delimiter`、`layout_recognize`、`html4excel`
- 针对不同文档类型（manual/table/qa/paper）选择不同 `chunk_method`

**召回质量策略**（检索阶段）：
- 使用 `/api/v1/retrieval`，设置 `top_k` 与 `similarity_threshold`
- 必要时引入 `metadata_condition`（过滤脏数据、缩小搜索空间）
- 需要更高精度时，引入 rerank（Ragflow 支持 rerank 相关配置）

**验证与监控**：
- 离线：构建金标问答集，做 Recall@K/Precision@K/HitRate
- 线上：记录命中率、空召回率、平均相似度、top_k 命中分布
- 质量回归：每次调整切块/召回配置必须跑回归集

## 6. API 约定

- `POST /kb/search`：`sources` 必传
- `sources = ["ragflow","mcp"]` 或 `["ultrarag","mcp"]`：并行检索再合并
- 响应统一 `SearchItem`，并输出 `meta`（含 ragflow/ultrarag/mcp 汇总信息）

## 6.1 输出结构（统一）

```json
{
  "items": [
    {
      "source": "ragflow",
      "kb_namespace": "kb.platform_common",
      "dataset_id": "ds_platform_common_v1",
      "doc_id": "doc_xxx",
      "chunk_id": "chunk_xxx",
      "score": 0.82,
      "title": "文档标题",
      "uri": "s3://bucket/path/doc.pdf#p=12",
      "quote": "..."
    },
    {
      "source": "mcp",
      "kb_namespace": "om.metadata",
      "dataset_id": "mcp",
      "doc_id": "service.db.schema.table",
      "chunk_id": "table",
      "score": 0.85,
      "title": "订单表",
      "entity_type": "table",
      "fqn": "service.db.schema.table",
      "payload": { "result": { "owners": [], "tags": [] } }
    }
  ],
  "error": "",
  "meta": {
    "ragflow": {
      "mode": "retrieval",
      "elapsed_ms": 120,
      "counts": { "raw": 18, "returned": 6 },
      "scores": { "min": 0.68, "max": 0.92, "avg": 0.79 }
    },
    "ultrarag": {
      "elapsed_ms": 90,
      "counts": { "raw": 15, "returned": 5 },
      "scores": { "min": 0.64, "max": 0.90, "avg": 0.77 }
    },
    "mcp": {
      "totalFound": 12,
      "returnedCount": 5,
      "quality": { "elapsed_ms": 95, "returned_count": 5, "scores": { "min": 0.7, "max": 0.9, "avg": 0.8 } }
    },
    "merge": {
      "elapsed_ms": 230,
      "pre_merge_count": 11,
      "returned_count": 6,
      "scores": { "min": 0.7, "max": 0.92, "avg": 0.81 }
    }
  }
}
```

## 6.2 内部调用链路（汇总）

- Ragflow：`kb-api` → `ragflow_adapter` → Ragflow HTTP API
- MCP：`kb-api` → `om_mcp_adapter` → OpenMetadata `/mcp` → `tools/call`

## 6.2.1 融合策略与评分规范（建议）

**问题**：Ragflow 的 `score` 是语义相似度；MCP 的结果是结构化匹配，语义不同。  
**原则**：不能直接线性对比，需要**归一化 + 权重策略**。

建议分层：
- A：Ragflow 语义命中（semantic score）
- B：MCP 字段/名称命中（structured score）
- C：MCP 血缘/影响面命中（structured score）

示例规则（可配置）：
- `final_score = alpha * semantic_score + beta * structured_score`
- `structured_score` 用**等级规则**或**规则打分**（而非相似度）

## 6.2.2 结构化结果语义化（建议）

MCP 返回的是结构化实体，**直接用于生成不一定有足够上下文**。  
建议增加“结构化→文本片段”的转换：

- 规则拼接：`表/字段/描述/标签` 生成可读文本
- 作为 rerank 或 LLM 输入的上下文片段
- 必要时再入向量索引（作为 hybrid 检索补充）

## 6.2.3 Rerank 组件（建议）

混合检索推荐增加 rerank：

- 召回（Ragflow + MCP） → rerank（embedding/LLM） → 排序输出
- 用于提升多源结果的相关性与一致性

## 6.2.4 可执行实现清单（接口字段 / 组件骨架 / 规则模板）

### A. 接口字段扩展（SearchRequest）

建议新增可选字段（默认关闭，逐步灰度）：
- `enable_rerank: bool = false`
- `rerank_topk: int = 50`（rerank 入参候选数）
- `structured_weight: float = 0.4`（结构化权重）
- `semantic_weight: float = 0.6`（语义权重）
- `structured_score_mode: enum["rule","embed"] = "rule"`
- `structured_level_weights: {field: 1.0, table: 0.8, lineage: 0.6}`

### B. Rerank 组件骨架

模块建议：
- `kb-api/app/rerank.py`
- `kb-api/app/structured_text.py`

Rerank 伪代码：
```
inputs = ragflow_hits + mcp_hits
if enable_rerank:
  candidates = select_topk(inputs, rerank_topk)
  scores = rerank_model.score(query, candidates.text)
  return sort_by(scores)
else:
  return merge_items(inputs)
```

### C. structured → text 规则模板

结构化结果需转为“可读上下文”：

模板示例：
- 表级：
  - `表 {name}：{description}；领域 {domain}；标签 {tags}`
- 字段级：
  - `字段 {column_name}：{description}；类型 {data_type}；口径 {dataDefinition}`
- 血缘级：
  - `{upstream} → {current} → {downstream}（上下游血缘）`

输出字段：
- `structured_text`：用于 rerank/LLM 提示
- `structured_level`：field/table/lineage

### D. 融合打分规则（可配置）

```
semantic_score = ragflow_score (0~1)
structured_score = level_weight (0~1)
final_score = semantic_weight * semantic_score + structured_weight * structured_score
```

### E. 回归验证清单（必做）

- 评测集：最少 30~50 条金标问答
- 指标：Recall@K / Precision@K / HitRate / 平均相似度
- 变更准入：切块/召回/融合策略调整前后必须跑回归集

## 6.3 质量指标与监控埋点（kb-api）

**日志字段（建议结构化输出）**：
- `event`: `kb.search`
- `sources`: `["ragflow","mcp"]` 或 `["ultrarag","mcp"]`
- `dataset_ids`: 请求的 dataset 列表
- `topk` / `min_score`
- `elapsed_ms`：整体耗时
- `pre_merge_count` / `returned_count`
- `error_count`
- `scores.avg/min/max`（合并结果）
- `ragflow.counts.raw/returned`、`ragflow.scores.*`
- `ultrarag.counts.raw/returned`、`ultrarag.scores.*`
- `mcp.returned_count`、`mcp.scores.*`、`mcp.enriched_count`

**监控埋点（metrics）**：
- `kb_search_latency_ms{source}`：检索耗时（ragflow/ultrarag/mcp/merge）
- `kb_search_hits{source}`：返回条数
- `kb_search_empty_ratio{source}`：空召回比率
- `kb_search_avg_score{source}`：平均分
- `kb_search_error_count{source}`：错误数

**接口返回增强（SearchResponse.meta）**：
- `meta.ragflow`：ragflow 检索统计与质量指标
- `meta.ultrarag`：ultrarag 检索统计与质量指标
- `meta.mcp`：mcp 检索统计与质量指标
- `meta.merge`：合并结果统计与质量指标

## 7. File Manager 借鉴与规避

借鉴点：

- 内容指纹去重（sha256）
- 冲突策略（覆盖/重命名/跳过）
- 元数据扩展（JSON）
- 安全路径与文件名清洗

规避点：

- 不使用 MD5 作为唯一标识
- 不做跨租户全局去重
- 不在请求内启线程
- 不一次性读入大文件

## 8. 模块骨架与待完成

待完成任务（Skeleton）：

- **kb-api**：参数校验、鉴权、并行编排、合并排序
- **ragflow-adapter**：dataset 映射、字段映射、异常处理
- **mcp-adapter**：JSON-RPC 调用、字段映射、详情/血缘补充
- **file-manager**：本地存储（写入文件系统）路径规范、sha256 去重、冲突策略
- **metadata-db**：表结构、索引、审计字段
- **ingest-worker**：入队/重试/死信、状态回写
- **observability**：任务统计、失败率、延迟

## 9. 元数据库 schema 草案

- `docs/metadata_db_schema.sql`

## 10. 架构图（组件与交互）

```mermaid
flowchart LR
  Client[Client/Runtime] --> KB[KB API (FastAPI)]
  KB -->|文档检索| RF[ragflow_adapter]
  KB -->|元数据检索| MCP[om_mcp_adapter]
  RF -->|HTTP| Ragflow[Ragflow Service]
  MCP -->|JSON-RPC tools/call| OM[OpenMetadata /mcp]
  KB --> DB[(Metadata DB)]
  KB --> FS[(Local File Store)]
  Worker[Ingest Worker] -->|jobs| DB
  Worker -->|upload/parse| Ragflow
```
