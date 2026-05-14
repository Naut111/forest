# 运维启动与排障手册（草案）

本手册用于本地/测试环境的启动顺序、健康检查与常见故障处理。

## 1. 启动顺序（建议）

1. **依赖服务**：Ragflow / UltraRAG / OpenMetadata
2. **KB API**：FastAPI 服务（对外入口）
3. **Ingest Worker**：异步入库队列执行器

说明：
- KB API 在检索时依赖 Ragflow/UltraRAG/MCP
- Ingest Worker 在入库时依赖 Ragflow/UltraRAG

## 2. 环境变量检查

必备：
- `KB_DEFAULT_INGEST_ENGINE`
- `KB_DEFAULT_DATASET_ID`
- `RAGFLOW_BASE_URL` / `RAGFLOW_TOKEN`（启用 Ragflow）
- `ULTRARAG_BASE_URL` 或 `ULTRARAG_MCP_BASE_URL`（启用 UltraRAG）
- `MCP_BASE_URL` / `MCP_AUTH_TOKEN`（启用 OpenMetadata MCP）

入库增强（可选）：
- `KB_INGEST_MAX_ATTEMPTS`
- `KB_INGEST_RETRY_HTTP_CODES` / `KB_INGEST_FATAL_HTTP_CODES`
- `KB_INGEST_ALERT_WEBHOOK_URL` / `KB_INGEST_ALERT_SLACK_WEBHOOK_URL`

## 3. 快速健康检查

KB API（HTTP）：
- `GET /health`（如已实现）
- `POST /api/kb/search`（最小检索）

Ragflow：
- `GET /api/v1/datasets`（认证校验）
- `POST /api/v1/retrieval`（检索通路）

UltraRAG：
- HTTP 模式：`POST /search`（retriever）
- MCP 模式：`POST /mcp`（tools/call）

OpenMetadata MCP：
- `POST /mcp`（tools/call，需 Authorization + Accept）

## 4. 常见故障与处理建议

### 4.1 Ragflow 上传失败
- 检查 `RAGFLOW_TOKEN` 是否过期
- 确认 `ragflow_dataset_map.yaml` 映射正确

### 4.2 UltraRAG 入库无结果
- 确认 `ULTRARAG_CORPUS_PATH` 可写
- 若启用索引重建，检查 `ULTRARAG_INDEX_COMMAND` 可执行

### 4.3 OpenMetadata MCP 500 / 406
- `Accept: application/json, text/event-stream`
- `Authorization: Bearer <token>`

### 4.4 Ingest Worker 死信
- 查看 `ingest_job_deadletters`
- 确认错误码是否被错误分类为 fatal

## 5. 日志与观测

推荐关注：
- KB API：search latency / error count
- Ingest Worker：job 状态、重试次数、死信数量
- Ragflow/UltraRAG/MCP：外部依赖可用性
