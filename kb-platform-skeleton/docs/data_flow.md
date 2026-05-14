# 数据流与检索流

## 数据流（采集 → 索引）

1. 数据接入（文件/数据库/接口）
2. 文件本地存储（写入文件系统 + 元数据写入）
3. 去重与冲突处理（内容指纹 + 覆盖/重命名/跳过）
4. 属性/标签写入（`attributes` / `tag_ids`）
5. 入队（本地存储后进入入库队列，按 `ingest_engine` 选择 Ragflow / UltraRAG）
6. 解析与清洗（去噪、规范化）
7. 切块（按标题层级/段落）
8. 向量化（embedding）
9. 索引构建（dense + sparse）
10. 注册发布（dataset_id / 版本）
11. 失败重试（RETRYING）与死信归档（DEAD）

## 检索流（query → 引用）

1. 接收 `kb.search` 请求（sources 必传）
2. dataset 过滤 + 并行召回
   - ragflow：文档检索
   - ultrarag：可选文档检索
   - mcp：元数据检索
3. 属性过滤（`attribute_filters`）
4. 合并/去重/排序
5. 输出 citations（doc_id / chunk_id / uri / score）

