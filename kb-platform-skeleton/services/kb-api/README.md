# kb-api

**职责**
- 对外提供 `kb.search` 接口（HTTP + MCP）
- 负责鉴权、dataset 过滤、检索流水线编排
- 并行调用 Ragflow + OpenMetadata MCP 并合并结果
- 统一输出 citations，供 runtime 引用

**核心接口**
- `POST /kb/search`
- `GET /health`
- `POST /api/kb/files:upload`
- `GET /api/kb/files/{file_id}`
- `GET /api/kb/files/{file_id}:status`
- `POST /api/kb/files:status`
- `GET /api/kb/ingest_jobs/{job_id}:status`
- `POST /api/kb/ingest_jobs:status`
- `POST /api/kb/files/{file_id}:set_attributes`
- `POST /api/kb/files/{file_id}:reingest`
- `POST /mcp`（tools/list / tools/call: kb.search）

**检索流水线建议**
1. 输入校验（query / dataset_ids / sources）
2. 权限过滤（强制以 dataset_ids 为准）
3. 并行召回（ragflow 文档检索 + mcp 元数据检索）
4. 属性过滤（`attribute_filters`）
5. 合并/去重/截断
6. 返回 items + error + meta

## RAGFlow 适配

如使用 RAGFlow，请在 kb-api 内引入 `app/adapters/ragflow.py`：
- 读取 `configs/ragflow_dataset_map.yaml` 做 dataset 映射
- 将 RAGFlow 返回字段映射为 `kb.search` 结构
- 缺失字段通过 hash 补齐（稳定可追溯）

**农业数据解析**：
- 完全依赖 RAGFlow 语义理解（不需要配置文件）
- 表结构识别通过 Prompt 配置（`configs/prompts/table_structure_recognition_prompt.md`）
- 字段类型自动推断
- 添加新表只需在 Prompt 中添加特征

## openmetadat-MCP 适配

如使用 OpenMetadata MCP：
- MCP 服务部署在 OpenMetadata `/mcp`
- 请求必须带 `Authorization` 头
- 通过 `search_metadata` 获取资产，再按需补充 `get_entity_details` / `get_entity_lineage`

## 文件上传/本地存储/入库（骨架）
- 上传：`POST /api/kb/files:upload`
- 本地存储（写入文件系统）：本地目录 `KB_STORAGE_ROOT`
- 入库：入队 `ingest_jobs`（由 ingest worker 异步处理）
- 上传字段：`tag_ids` / `attributes`（JSON 对象字符串）
- 属性更新：`POST /api/kb/files/{file_id}:set_attributes`
- 状态查询：`GET /api/kb/files/{file_id}:status`（支持 version / file_version_id）
- 批量状态：`POST /api/kb/files:status`
- 任务状态：`GET /api/kb/ingest_jobs/{job_id}:status`
- 任务批量：`POST /api/kb/ingest_jobs:status`

## 启动方式

```bash
pip install -r services/kb-api/requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 18080
```

