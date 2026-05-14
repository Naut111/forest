# OpenMetadata MCP 接入说明

本文档说明 OpenMetadata MCP 的接入方式、核心 API、输入/输出与 KB 侧映射。

## 1. 目标与边界

- 目标：提供**结构化元数据检索**与**实体详情/血缘**能力。
- 边界：MCP 负责“权威元数据”，KB 侧只做检索编排与结果统一。

## 2. 调用方式

- **端点**：`POST /mcp`
- **协议**：JSON-RPC 2.0，`method = tools/call`
- **认证**：HTTP Header 必须带 `Authorization`
- **Header**：需要 `Accept: application/json, text/event-stream`
- **注意**：部分 MCP 版本要求在 `arguments` 中也传 `Authorization`

## 3. 核心 API（用途 / 输入 / 输出）

### 3.1 搜索元数据

- **工具**：`search_metadata`
- **用途**：按关键词检索实体
- **输入**：
  - `query`: 查询文本
  - `queryFilter`: JSON 字符串（ES query）
  - `size`: 返回条数
  - `fields`: 返回字段列表
  - `Authorization`: 认证（可选，视实现）
- **输出**：`results[]`（实体列表）、`totalFound/returnedCount`

### 3.2 获取实体详情

- **工具**：`get_entity_details`
- **用途**：补充字段、标签、描述等详情
- **输入**：`entity_type`、`fqn`
- **输出**：实体完整详情 JSON

### 3.3 获取实体血缘

- **工具**：`get_entity_lineage`
- **用途**：查询上下游血缘关系
- **输入**：`entity_type`、`fqn`、`upstream_depth`、`downstream_depth`
- **输出**：血缘关系 JSON

## 4. KB 侧输出映射

MCP 结果映射为 `SearchItem`：

- `source = "mcp"`
- `doc_id = fullyQualifiedName`
- `chunk_id = entityType`
- `score`：按结果顺序计算（配置 `score_base/score_decay`）
- `payload`：保留 MCP 原始结果 + 可选详情/血缘

## 5. 示例（JSON-RPC）

```json
{
  "jsonrpc": "2.0",
  "id": "req-001",
  "method": "tools/call",
  "params": {
    "name": "search_metadata",
    "arguments": {
      "query": "订单表 字段 口径",
      "queryFilter": "{\"query\": {\"query_string\": {\"query\": \"订单表 字段 口径\"}}}",
      "size": 5,
      "fields": "columns,domain,dataProducts,owners,tags",
      "Authorization": "Bearer <OM_TOKEN>"
    }
  }
}
```

## 6. 质量保障（简要）

- **召回质量**：控制 `size` 与 `fields`，必要时引入二次筛选或重排
- **结果完整性**：按需开启 `get_entity_details` / `get_entity_lineage` 补充
