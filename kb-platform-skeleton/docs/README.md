# docs

文档目录，用于维护 KB 平台的架构、流程与运维说明。

建议包含：
- `architecture.md`：服务划分与职责
- `data_flow.md`：采集与检索链路
- `design/overview.md`：设计阶段总览（工作流/架构/MCP）
- `ops_runbook.md`：启动顺序/健康检查/排障建议
- `deadletter_handling.md`：死信归档与复处理流程
- `ingest_consistency.md`：入库一致性约束
- `metadata_db_schema.sql`：元数据库 schema 草案
- `openapi.yaml`：KB API 对外接口定义
- `ragflow_integration.md`：Ragflow 接入说明（API/输入输出）
- `ultrarag_integration.md`：UltraRAG 接入说明（API/输入输出）
- `om_mcp_integration.md`：OpenMetadata MCP 接入说明（API/输入输出）
- `om_mcp_adapter.md`：MCP 适配层说明（om_mcp_adapter）

## 下一步 TODO（生产级）

- **上传/入库并发测试**：多线程/多进程压测上传，验证本地存储（写入文件系统）、队列、Ragflow/UltraRAG 入库吞吐与重试
- **多租户隔离**：严格校验 `tenant_id/space_id`，补齐 DB 索引与权限边界测试
- **召回高并发**：并行检索限流、连接池、超时控制、缓存策略与回压
- **可观测性**：端到端监控指标、日志结构化与 Trace 链路打通
- **稳定性回归**：入库失败/重试/死信场景的自动化回归用例
- **安全与权限**：鉴权/鉴别、细粒度权限、审计日志、敏感信息脱敏
- **可靠性**：备份/恢复、数据一致性校验、幂等策略与回放机制
- **容量与成本**：存储/索引增长策略、冷热分层、配额与限流
- **发布与变更**：灰度/回滚、版本兼容、配置变更流程
- **质量评测**：检索评测集、指标基线、回归门禁（召回/准确率）
- **适配层（Ragflow/UltraRAG/MCP）**：错误码分类/重试语义统一、payload 规范、依赖健康检查
- **文件系统与元数据**：大文件/断点续传、校验与去重一致性、归档与清理策略、删除合规（软删/保留期/审计）
- **API 层**：请求幂等键、速率限制、批量上传/删除、分页/排序一致性、删除接口与审计
- **MCP 层**：对外 MCP Server 支持、工具清单与权限边界、超时/并发/限流、协议兼容性测试