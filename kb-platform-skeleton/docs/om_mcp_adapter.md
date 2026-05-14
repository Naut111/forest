# OpenMetadata MCP Adapter 说明

本文档说明 `kb-api/app/adapters/om_mcp.py` 的职责、输入/输出与调用约定，面向研发与运维使用。

## 1. 适配层职责

- 封装 OpenMetadata MCP 的 JSON-RPC `tools/call` 调用
- 统一将 MCP 结果映射为 `SearchItem`
- 可选补充实体详情与血缘信息
- 输出质量指标用于监控与回归验证

## 2. 关键配置

- `MCP_BASE_URL`：OpenMetadata 服务地址
- `MCP_AUTH_TOKEN`：访问令牌
- `MCP_AUTH_PREFIX`：认证前缀（默认 Bearer）
- `MCP_FIELDS`：搜索返回字段
- `MCP_ENRICH_DETAILS` / `MCP_ENRICH_LINEAGE`
- `MCP_ENRICH_LIMIT`：最多补充的结果数

## 2.1 相关代码位置（本仓库）

- 适配层实现：`kb-platform-skeleton/services/kb-api/app/adapters/om_mcp.py`
- 服务入口编排：`kb-platform-skeleton/services/kb-api/app/main.py`
- 配置加载：`kb-platform-skeleton/services/kb-api/app/core/config.py`
- API 模型：`kb-platform-skeleton/services/kb-api/app/core/models.py`
- 接口契约：`kb-platform-skeleton/docs/openapi.yaml`

## 3. 输入与输出

### 输入

适配层入口：`search_mcp(req: SearchRequest)`

- `req.query`：检索关键词
- `req.topk`：返回条数
- `req.include_quote` / `req.quote_max_chars`：是否生成摘要

### 输出

- `items: List[SearchItem]`
- `errors: List[str]`
- `meta: Dict[str, Any]`（含质量指标）

## 4. 调用的 MCP 工具

### 4.1 `search_metadata`

- **作用**：元数据检索
- **输入**：`query` / `queryFilter` / `size` / `fields`
- **输出**：`results[]` + `totalFound/returnedCount`

### 4.2 `get_entity_details`（可选）

- **作用**：实体详情补充
- **输入**：`entity_type` / `fqn`
- **输出**：实体详情 JSON

### 4.3 `get_entity_lineage`（可选）

- **作用**：实体血缘补充
- **输入**：`entity_type` / `fqn` / `upstream_depth` / `downstream_depth`
- **输出**：血缘关系 JSON

## 5. 映射规则（SearchItem）

- `source = "mcp"`
- `doc_id = fullyQualifiedName`
- `chunk_id = entityType`
- `score`：按 rank 生成（`score_base/score_decay`）
- `payload`：包含原始结果与可选补充信息

## 6. 质量指标（meta）

- `meta.quality.elapsed_ms`
- `meta.quality.returned_count`
- `meta.quality.enriched_count`
- `meta.quality.scores.{min,max,avg}`

## 7. 注意事项

- MCP 响应的 `result.content[0].text` 需解析为 JSON
- 某些环境要求 `Authorization` 同时出现在 Header 与 arguments
