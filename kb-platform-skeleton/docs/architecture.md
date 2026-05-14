# 架构说明

## 核心模块

- **kb-api**：对外提供 `kb.search` 接口，统一鉴权与召回流水线（FastAPI）。
- **kb-mcp-server（必备）**：对外提供 MCP tools/call 能力，与 `kb.search` 结果对齐。
- **ingest**：文档采集、解析、清洗、元数据抽取。
- **chunking**：切块策略与规则管理。
- **embedding**：向量生成与批处理。
- **indexer**：向量索引与稀疏索引管理。
- **reranker**：重排与置信度校验。
- **registry**：namespace/dataset 注册与生命周期管理。
- **file-manager（本地）**：本地存储（写入文件系统）、去重、冲突处理、元数据扩展。
- **Metadata DB（本地元数据库）**：记录文件/版本信息、入库任务状态、运行审计与追踪


## 存储抽象

- **doc-store**：原始文档与解析后正文。
- **metadata-store**：文档、chunk 与权限元数据。
- **vector-store**：向量索引与版本管理。

## 多通路检索（RAGFlow / UltraRAG + OpenMetadata MCP）

kb-api 在检索阶段并行调用（按 `sources` 选择）：
- **RAGFlow**：非结构化文档检索（切块 + 向量召回）
- **UltraRAG（可选）**：可替代/对比的文档检索引擎（MCP 原生）
- **OpenMetadata MCP**：结构化资产检索（表/字段/指标/血缘/术语）

并行结果合并后输出统一的 `kb.search` 结构。

## 架构图（总体组件关系）

```
Client/Runtime
  |--> KB API (HTTP)
  |       \--------------------> om_mcp_adapter -> OpenMetadata /mcp
  |       +--------------------> ragflow_adapter -> RAGFlow
  |       +--------------------> ultrarag_adapter -> UltraRAG
  |       +--------------------> Local File Store (本地存储)
  |       +--------------------> Metadata DB (写入文件/版本/任务元数据)
  |
  |--> KB MCP Server (MCP tools/call)
          \--------------------> KB API (内部调用 kb.search)

Ingest Worker ---> Metadata DB (领取/回写任务状态)
Ingest Worker ---> RAGFlow (上传/解析/切块)
```

## 工作流图（上传与入库）

```
Client -> KB API -> Local FS (本地存储 + sha256)
                 -> Metadata DB (files/file_versions)
                 -> Metadata DB (ingest_jobs)
Ingest Worker -> Metadata DB (领取任务)
Ingest Worker -> RAGFlow / UltraRAG (上传/解析/切块)
Ingest Worker -> Metadata DB (回写 READY/FAILED)
```

## 工作流图（检索与合并）

```
Client -> KB API
  |-> RAGFlow (/api/v1/retrieval)
  |-> UltraRAG (optional)
  |-> OpenMetadata MCP (/mcp tools/call)
KB API -> 合并/去重/排序 -> Client (SearchResponse)

MCP Client -> KB MCP Server -> KB API -> SearchResponse
```

## 流程说明（分开理解）

### 1) 上传文件流程

- 仅走 **KB API → 本地存储 → Metadata DB → Ingest Worker → Ragflow**
- **不会调用 OpenMetadata MCP**
- MCP 与文件上传无关，仅用于检索阶段的结构化上下文

### 2) 召回检索流程

- **并行检索发生在 KB API 内部（按 sources 选择）**
  - Ragflow：语义向量召回
  - UltraRAG：可选文档召回（用于对比/替换）
  - OpenMetadata MCP（om_mcp）：结构化元数据检索
- **结果汇总/去重/排序**发生在 KB API（merge 阶段）

## 状态机图（文件版本入库）

```
NEW -> STORED -> ENQUEUED -> INGESTING -> READY
                          \-> FAILED
                          \-> RETRYING -> INGESTING
FAILED -> DEAD (死信归档)
READY/FAILED -> REINGEST -> ENQUEUED
ANY -> DELETED
```

## 部署拓扑图（含网关/鉴权/监控）

```
Users
  |
  v
API Gateway / Ingress
  |
  +--> Auth Service (JWT/OAuth2)
  |
  +--> KB API (FastAPI)
  +--> KB MCP Server (必备)
          | \
          |  \
          |   +--> RAGFlow
          |   +--> UltraRAG
          |   +--> OpenMetadata /mcp
          |
          +--> Local File Store
          +--> Metadata DB
          +--> Ingest Worker
  
Observability
  +--> Logs (ELK/Cloud Logs)
  +--> Metrics (Prometheus/Grafana)
  +--> Tracing (OpenTelemetry/Jaeger)
```

## RAGFlow / UltraRAG 作为后端

若采用 RAGFlow 或 UltraRAG，建议通过 kb-api 的适配层完成：
- dataset_id → ragflow_dataset_id / ultrarag_collection_name 映射
- 返回字段补齐与标准化

## 本地文件管理

- 内容指纹去重（sha256）与冲突策略（覆盖/重命名/跳过）
- 元数据扩展字段（JSON）
- 安全的文件名与路径清洗
- 异步入库与状态跟踪（避免请求内线程）
