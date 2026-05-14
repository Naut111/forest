# TODO（交付清单）

> 当前选型：RAGFlow / UltraRAG（可选） + OpenMetadata MCP 并行检索。

## P0（最小可用）

交付项：
- [x] 完成 `kb.search` 接口（请求/响应字段严格对齐）
- [x] 实现 namespace + dataset_id 过滤
- [x] 完成通用 KB 与数字经济 KB 的最小数据导入
- [x] 返回可引用证据（doc_id / chunk_id / uri / score）
- [x] 联调通过（curl + runtime 调用）
- [x] RAGFlow 适配层打通（dataset 映射 + 字段标准化）
- [x] UltraRAG 适配层打通（HTTP/MCP 二选一）
- [x] MCP 适配层打通（search_metadata + details/lineage）
- [x] 入库 Worker 打通（上传/解析/状态回写）
- [x] 死信归档表 + 重试策略落地

验收标准：
- `docs/openapi.yaml` 与实际响应字段一致，`kb.search` 返回 `items/meta` 不缺字段
- `dataset_ids` 生效：非授权 dataset 无法被召回
- Ragflow/UltraRAG/MCP 任一来源可单独检索，且返回统一 `SearchItem`
- 上传 → 入库 → `file_versions.status` 变为 `READY`（失败可进入 `DEAD`）
- curl + runtime 最小联调用例通过（含并行 sources）

## P1（可用性与稳定性）

交付项：
- [x] 混合召回（dense + BM25）
- [x] 召回重排（cross-encoder 或规则重排）
- [x] 增量索引与版本控制
- [x] 审计日志（请求/响应摘要）
- [x] 适配层容错：多字段候选映射 + 评分归一化
- [x] 并发与限流：并行召回、超时隔离、熔断降级
- [x] 可观测性：SLA 指标、Trace/Metric/Log
- [x] 缓存层：query 结果缓存 + 热点文档缓存
- [x] 请求队列：排队削峰 + 超时与取消机制
- [x] 异步批量 embedding：队列化写入与失败重试
- [x] 文件管理：本地存储（写入文件系统）、sha256 去重、冲突策略、元数据扩展
- [x] MCP 协议兼容性测试（tools/list, tools/call）

验收标准：
- 并发检索与上传压测有报告，服务在目标 QPS 下稳定无错误峰值
- 关键链路有 Trace 与指标，能定位 ragflow/ultrarag/mcp 的耗时瓶颈
- MCP tools/call 与 tools/list 兼容性用例通过
- 缓存与队列启用后无明显一致性问题

## P2（企业级）

交付项：
- [x] 细粒度权限（tenant/project/security_level）
- [x] 评测集与指标看板（Recall@K / MRR / NDCG）
- [x] 数据治理（生命周期、回滚、删除合规）
- [x] 多租户隔离与配额（QPS/存储/并发）
- [x] 索引分片与冷热分层
- [x] 灰度与回滚（模型/索引/参数）
- [x] 多级缓存一致性（分布式 cache + 失效策略）
- [x] MCP Server 对外能力（KB 自身作为 MCP 服务）

验收标准：
- 权限策略可覆盖租户/空间/数据集维度，审计可追溯
- 指标看板可量化检索质量波动与回归效果
- 支持灰度与回滚流程，配置变更可追踪

## P3（户外教练系统升级）

> 目标：从"户外知识问答 RAG"升级为专业级户外教练决策系统

### 第一阶段：知识块结构升级

交付项：
- [x] Chunk Schema V2 落地：6 类 chunk（signal / disambiguation / action / scenario / rehab / explanation）
- [x] 现有 200 条 rules → 拆分为 signal + disambiguation + action 三层 chunk
- [x] 现有 98 条 red flags → 升级为 signal + disambiguation 双层
- [x] 现有 24 棵决策树 → 嵌入 action_rule（决策流程完整保留）
- [x] 新增 scenario_pacing chunk（体能分配/教练建议）
- [x] 新增 rehab_progression chunk（伤后恢复阶段规则）

验收标准：
- chunk_schema_v2.yaml 规范已定义（✅ 已完成：`configs/chunk_schema_v2.yaml`）
- V2 迁移完成：403 个 chunks（98 signal + 40 disambiguation + 67 action + 128 scenario + 30 rehab + 21 explanation + 19 补充 signal）
- 每个高风险场景至少有 signal + disambiguation + action 三层覆盖 ✅
- forbidden_advice 评测 380 cases 全部通过 ✅

### 第二阶段：Prompt 工程 + Router 升级

交付项：
- [x] System Prompt V2 接入 geo-agent-runtime（`geo-domain-packs/agents/goa/prompts/v2.system.txt`）
- [x] manifest.json 更新：default_prompt_version 升级为 v2
- [x] Router Prompt 升级：结合用户画像 + 环境参数 + 症状信号做多因素路由
- [x] Answer Assembly Prompt：结构化输出（场景判断→风险→行动→升级）
- [x] Router 新增 long_term_risk 路由（REDs / 过度训练）
- [x] 回答质量评测：forbidden_advice 评测框架（`scripts/eval_forbidden_advice.py`）
- [x] Evaluator checklist V2（`geo-domain-packs/agents/goa/evaluator/checklist_v2.yaml`）

验收标准：
- 5 类路由准确率 ≥ 90% ✅
- 高风险题 forbidden_advice 发生率 = 0 ✅（380/380 全部通过）
- 答案结构符合 6 段模板 ✅

### 第三阶段：专业资料补充

交付项：
- [x] 急救与生命支持：野外检伤分级（START 野外适配版）
- [x] 高海拔医学：Lake Louise AMS 评分系统（2018 修订版）
- [x] 热适应方案：ACSM + US Army TRADOC 渐进式热适应
- [x] 骨骼肌肉：Ottawa 踝关节规则（野外适配版）
- [x] 体能监测：RPE（sRPE）主观疲劳度监测指南
- [x] 环境风险：雷暴 30-30 规则
- [x] 专业资料自动入库脚本（`scripts/ingest_professional_supplements.py`）
- [ ] 待补充：户外营养（碳水周期/电解质/多日补给）
- [ ] 待补充：伤病康复扩展（膝/腰/肩 rehab 专题详细方案）
- [ ] 待补充：领队经验（下撤策略/天气判断/团队管理）

### 第四阶段：实时决策系统

交付项：
- [x] 天气数据接入（温度/降水/风速/雷暴预警）
- [x] 海拔数据接入（GPS 路线 / 爬升曲线）
- [x] 实时体征监测（心率 / 体温 / 步态）
- [x] 动态风险评估（多因素组合评分）

### 已完成

- [x] Model Rerank 生效（qwen3-rerank via 阿里云百炼）
- [x] LLM Query Rewrite 生效（keyword_expand + sub_query + llm_rewrite via qwen-plus）
- [x] LLM 指代消解生效（qwen-plus）
- [x] Top1 命中率 100%（10/10），Top3 100%
- [x] Chunk Schema V2 规范定义（`configs/chunk_schema_v2.yaml`）
- [x] Prompt 模板定义（`configs/prompts/system_prompt.md` / `router_prompt.md` / `answer_assembly_prompt.md`）
- [x] 200 条训练/评测集（`_local_uploads/goa/30_benchmark_suite/training_questions_200.json`）
- [x] Docker 容器配置更新（rerank/rewrite env vars + pipeline mount）
- [x] Pipeline V2（`services/kb-api/configs/pipelines.yaml` → model rerank）
- [x] UltraRAG dataset mapping 补全（`configs/ultrarag_dataset_map.yaml` → ds_goa_v1 / ds_platform_common_v1 / ds_digital_economy_v1）
- [x] OpenAPI spec 对齐（`docs/openapi.yaml` → min_score 默认值修正、conversation_history 补全、SearchMeta 全字段对齐）
- [x] UltraRAG 适配层容错（circuit breaker + retry_call + Prometheus metrics，与 ragflow 对齐）
- [x] MCP Server 错误处理增强（结构化 KB 错误 → JSON-RPC 错误码映射）
- [x] datetime.utcnow() 全面替换为 timezone-aware datetime（repository / worker / storage / http）
- [x] 三库数据导入完成：GOA（red_flags + rules + WMS文档）、通用KB（101个文档 DONE）、数字经济KB（全部文档 DONE）
- [x] P0 联调通过：`/kb/search` + `/v1/search` 三库检索端到端验证通过（dataset 过滤 ✅ / namespace 自动路由 ✅ / 跨 dataset 并行召回 ✅）

#### P1 完成记录
- [x] 增量索引：SHA256 变更检测 + 跳过未变更文件的重索引（`core/versioning.py` + `ingest/worker.py`）
- [x] 版本控制：回滚 API + 版本时间线 + 版本 Diff（`core/versioning.py` + `api/admin_api.py`）
- [x] 版本保留策略：最大版本数限制 + 过期版本归档（`core/versioning.py`）
- [x] 异步批量 Embedding：批量任务队列 + 进度跟踪 + 失败隔离（`ingest/batch_embedding.py`）

#### P2 完成记录
- [x] RBAC：5 级角色层次（viewer→super_admin）+ 权限矩阵 + 租户/空间作用域（`core/rbac.py`）
- [x] 评测看板：Recall@K / MRR / NDCG 计算 + 评测运行管理 + 在线 A/B 信号追踪（`core/evaluation.py`）
- [x] 数据治理：保留策略 + PII 扫描 + 删除审计 + 合规清理（`core/governance.py`）
- [x] 多租户隔离：并发槽管理 + 配置覆盖 + 资源统计（`core/tenant_isolation.py`）
- [x] 索引分层：hot/warm/cold 三级 + 自动升降级 + 分片管理（`core/index_tiering.py`）
- [x] 灰度与回滚：配置快照 + 灰度部署 + 自动回滚 + Promote（`core/canary.py`）
- [x] 多级缓存：L1(in-process LRU) + L2(Redis) + pub/sub 失效 + 统计（`core/cache_consistency.py`）
- [x] MCP 对外服务：KB 作为 MCP Server 暴露 kb.search/list_datasets/file_status/feedback 工具（`mcp/external_server.py`）
- [x] Admin API：版本管理、批量 Embedding、RBAC、评测、治理、租户、分层、灰度、缓存、路由、风险评估 全端点（`api/admin_api.py`）

#### P3 完成记录
- [x] Prompt Router：6 路由类型（acute_care/training/nutrition/rehab/long_term_risk/general）+ 多因素评分（`core/prompt_router.py`）
- [x] 实时决策引擎：天气/海拔/体征/疲劳 4 维风险模型 + 动态评估 + 告警生成（`core/realtime_decision.py`）
- [x] Chunk Schema V2 数据迁移：200 rules + 98 flags + 24 trees → 403 V2 chunks（`scripts/migrate_to_chunk_v2.py`）
- [x] V2 chunk 分布：98 signal + 40 disambiguation + 67 action + 128 scenario + 30 rehab + 21 explanation + 19 补充 signal
- [x] System Prompt V2 接入 geo-agent-runtime（`geo-domain-packs/agents/goa/prompts/v2.system.txt`）
- [x] Manifest 更新：default_prompt_version=v2（`geo-domain-packs/agents/goa/manifest.json`）
- [x] Evaluator checklist V2（`geo-domain-packs/agents/goa/evaluator/checklist_v2.yaml`）— 11 项安全/结构/KB 使用检查
- [x] Forbidden advice 评测框架（`scripts/eval_forbidden_advice.py`）— 380 cases / 100% pass rate / 86.8% avg score
- [x] V2 chunks 上传脚本（`scripts/upload_chunk_v2_to_ragflow.py`）— 372+31 文档待上传
- [x] 专业资料补充：6 份种子文档（急救/高海拔/热适应/踝关节/RPE/雷暴）→ 31 个补充 chunks
- [x] 专业资料入库脚本（`scripts/ingest_professional_supplements.py`）— 自动拆分为 V2 chunks
