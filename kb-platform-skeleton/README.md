# KB 平台工程骨架

本骨架用于指导 KB 工程实现
核心目标是提供**可检索、可追溯、可审计**的知识证据输出。

当前选型：**RAGFlow / UltraRAG（可选） + OpenMetadata MCP 并行检索**。

## 目录结构

```
kb-platform-skeleton/
  configs/                # 配置与清单（namespace / dataset / 默认检索参数）
  docs/                   # 架构与流程说明（含 OpenAPI）
  services/               # 当前实现（kb-api FastAPI）
  TODO.md                 # 交付计划
```

## OpenAPI

- `docs/openapi.yaml`

## 设计文档

- `docs/design/overview.md`
- `docs/metadata_db_schema.sql`

## RAGFlow / UltraRAG 方案

如果使用 RAGFlow 作为检索后端，请参考：
- `docs/ragflow_adapter.md`
- `configs/ragflow.env.example`
- `configs/ragflow_dataset_map.yaml`

如果使用 UltraRAG 作为检索后端，请参考：
- `docs/ultrarag_integration.md`
- `configs/ultrarag.env.example`
- `configs/ultrarag_dataset_map.yaml`

如果使用 OpenMetadata MCP 作为元数据检索后端，请参考：
- `configs/env.example` 中的 MCP 配置
- `docs/architecture.md` 的并行检索说明

## 最小接口契约（kb.search）

请求：
```json
{
  "query": "示例问题",
  "dataset_ids": ["ds_platform_common_v1", "ds_digital_economy_v1"],
  "sources": ["ragflow", "mcp"],
  "topk": 5,
  "min_score": 0.65,
  "include_quote": false,
  "quote_max_chars": 120
}
```

响应：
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
      "quote": "可选",
      "hash": "sha256:..."
    }
  ],
  "error": "",
  "meta": {
    "mcp": {
      "totalFound": 12,
      "returnedCount": 5
    }
  }
}
```

## 模块骨架与待完成

- **kb-api**：鉴权、并行编排、合并排序、统一输出
- **ragflow-adapter**：dataset 映射、字段归一、异常隔离
- **ultrarag-adapter**：HTTP/MCP 检索适配、并行 collection
- **mcp-adapter**：JSON-RPC 调用、详情/血缘补充、字段映射
- **file-manager**：本地存储（写入文件系统）、sha256 去重、冲突策略、路径清洗
- **metadata-db**：文件/版本/任务/审计表结构与索引
- **ingest-worker**：入队、重试、死信、状态回写

## 联调 curl 模板

```bash
curl -sS http://127.0.0.1:18080/kb/search \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "数字经济 数据产品 挖掘 的关键流程是什么？",
    "dataset_ids": ["ds_platform_common_v1", "ds_digital_economy_v1"],
    "sources": ["ragflow", "mcp"],
    "topk": 5,
    "min_score": 0.65,
    "include_quote": false,
    "quote_max_chars": 120
  }'
```

