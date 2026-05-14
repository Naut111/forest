# UltraRAG 接入说明

本文档描述 UltraRAG 作为可选检索引擎的接入方式、配置项与输入输出规范。

## 1. 目的与定位

- **定位**：文档类检索引擎（可与 Ragflow 并行或替代）
- **用途**：A/B 对比、质量评测、调参与灰度切换
- **策略**：通过 `sources=["ultrarag"]` 选择 UltraRAG

## 2. 接入方式（kb-api → ultrarag_adapter）

### 2.1 访问方式

- 由 `kb-api` 调用 `ULTRARAG_BASE_URL + ULTRARAG_SEARCH_PATH`
- 统一输出 `SearchItem`（`source="ultrarag"`）

### 2.2 关键配置

见 `configs/ultrarag.env.example`，常用参数：
- `ULTRARAG_MODE`（`http` 或 `mcp`）
- `ULTRARAG_ENABLED`
- `ULTRARAG_BASE_URL`
- `ULTRARAG_SEARCH_PATH`
- `ULTRARAG_AUTH_TOKEN` / `ULTRARAG_AUTH_HEADER` / `ULTRARAG_AUTH_PREFIX`
- `ULTRARAG_DATASET_MAP_PATH`
- `ULTRARAG_MCP_BASE_URL` / `ULTRARAG_MCP_TOOL_NAME`（仅 `ULTRARAG_MODE=mcp`）
- `ULTRARAG_CORPUS_PATH` / `ULTRARAG_INDEX_COMMAND`（用于入库）

## 3. 请求与响应（适配层约定）

### 3.1 请求字段（默认）

适配层默认使用以下字段（可通过环境变量调整）：

- `query_list`：检索文本列表（当前为单条 query）
- `top_k`：候选数量
- `query_instruction`：可选指令
- `collection_name`：集合名称（由 `ultrarag_dataset_map.yaml` 映射）

当 `dataset_ids` 传入多个时，适配层会按 dataset 并行调用（多 collection）。
建议在映射表中填写 `ultrarag_collection_name`（无则回退到 dataset_id）。

### 3.2 响应字段（约定）

适配层会优先解析 UltraRAG retriever 的返回结构：

- `ret_psg`：二维数组，每个 query 对应一组 passage 文本

若返回为通用结构（`items/results/hits`），则按字段归一化提取：

- `doc_id / document_id / file_id`
- `chunk_id / segment_id / id`
- `score / similarity / relevance`
- `content / text / chunk`（quote）
- `title / document_name / name`
- `uri / url / source`

## 4. 输出映射（统一 SearchItem）

输出示例（字段语义）：

- `source = "ultrarag"`
- `dataset_id`：KB 侧 dataset_id
- `doc_id`：文档标识（缺失时 hash 兜底）
- `chunk_id`：chunk 标识（缺失时 hash 兜底）
- `score`：按 rank 生成的相对分值（用于融合排序的占位分）
- `quote`：正文片段（可选）
- `payload`：保留原始响应片段

## 4.1 入库方式（UltraRAG）

- 默认使用 **“本地语料 + 重建索引”** 方式
- Worker 会把文件内容追加到 `ULTRARAG_CORPUS_PATH`
- 若配置 `ULTRARAG_INDEX_COMMAND`，会在追加后触发索引重建

可在 `ultrarag_dataset_map.yaml` 中为不同 dataset 指定：
- `corpus_path`
- `index_command`
- `index_workdir`

## 5. 适配层文件

- 代码文件：`services/kb-api/app/adapters/ultrarag.py`

## 6. TODO（接入落地）

- 当启用 `ULTRARAG_MODE=mcp` 时，需确认工具名称与返回格式
- 补齐字段映射与样例响应
- 增加错误码与重试策略
