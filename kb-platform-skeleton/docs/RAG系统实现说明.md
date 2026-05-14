# GOA KB RAG 系统实现说明

> 本文档面向两类读者：**不熟悉 RAG 的同事**（前半部分讲清概念、架构、数据流和设计理由），**需要落地的工程师**（后半部分逐模块说明实现与 GOA 预处理/分类）。

**文档结构**  
- **零**：RAG 是什么、和普通搜索/问答的区别（给零基础读者）  
- **一**：架构总览、数据流、为什么这样设计  
- **二**：以 GOA 为例——文件如何预处理、分类、入库顺序、Chunk V2 动机（重点：为什么要这样做）  
- **三～十**：各模块实现细节（请求入口、检索 10 步、召回源、Pipeline、Registry、入库、缓存与观测、小结表）

---

## 零、RAG 是什么？为什么需要它？

### 0.1 一句话理解 RAG

**RAG = Retrieval-Augmented Generation（检索增强生成）**  
意思是：**先根据用户问题从知识库里「查」出相关片段，再把这些片段和问题一起交给大模型「生成」回答**，而不是让模型只凭自己的训练记忆回答。

可以类比成：

- **没有 RAG**：问律师一个专业问题，他只凭自己的记忆答，可能过时、可能记错。
- **有 RAG**：律师先查案卷和法条（检索），再结合查到的内容给你写意见（生成），回答有据可查、可更新。

所以：**知识库负责「有什么知识」，检索负责「该用哪几条」，生成负责「怎么组织成回答」**。  
我们这套系统主要解决的是：**如何把「知识」整理好、查得准、并在回答时用得对（尤其是安全场景）**。

### 0.2 和普通搜索、普通问答的区别

| 对比项 | 普通关键词搜索 | 普通大模型问答 | RAG 系统 |
|--------|----------------|----------------|----------|
| 依据 | 关键词匹配 | 模型内部参数 | **你的知识库**（可审计、可更新） |
| 更新知识 | 改索引/改网页 | 重新训练/微调 | **改知识库内容或配置即可** |
| 回答风格 | 给链接/摘要 | 自由发挥 | **可约束**（先安全、再建议、禁止某类话） |
| 典型用途 | 找文档 | 闲聊/通用问答 | **专业领域、安全敏感、需引用来源** |

我们的场景是「户外安全 + 训练建议」：既要**查得准**（症状、环境、规则），又要**答得稳**（不给出危险建议、优先红旗和升级条件）。所以需要：**分层知识 + 可控召回 + 明确优先级**，这就是下面架构和数据流要解决的问题。

---

## 一、架构总览：一问一答背后发生了什么

### 1.1 数据流（用户问一句 → 拿到回答）

```
用户提问：「高原徒步第三天头痛加重怎么办？」
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ ① 请求进入 API（/kb/search 或 /v1/search）                                    │
│    带上：问题文本、要查哪个知识库（namespace/dataset_ids）、要查几条（topk）   │
└─────────────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ ② 权限与配置                                                                │
│    校验 dataset 是否允许查 → 选一条「检索流水线」（Pipeline）→ 看是否走缓存   │
└─────────────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ ③ 检索流水线（10 步）                                                        │
│    补全指代 → 改写/扩展问题 → 向 RAGFlow/UltraRAG 等发起检索 → 多源结果合并   │
│    → 去重与重排 → 截断到 topk → 权限过滤 → 输出「相关片段列表」               │
└─────────────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ ④ 调用方（如 geo-agent-runtime）                                             │
│    把「问题 + 检索到的片段」交给大模型，按 System Prompt 生成最终回答         │
│    （我们 KB 只负责到 ③，生成由上层 Agent 完成）                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

也就是说：**我们的 RAG 系统 = ② + ③**，负责「在正确的知识库里，用正确的流程，查出正确优先级的一批片段」；**「怎么说人话」由上层 LLM 和 Prompt 负责**。

### 1.2 整体架构图（与代码对应）

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 调用方（geo-agent-runtime / MCP / 直接 HTTP）                                 │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  API 层                                                                      │
│  POST /kb/search 或 POST /v1/search → SearchRequest → run_search()           │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  search_service.run_search()                                                 │
│  • 校验 dataset_ids（registry）                                               │
│  • 多租户 ACL（enforce_dataset_acl）                                          │
│  • Pipeline 选择（灰度/租户/namespace）                                       │
│  • 租户配额检查                                                               │
│  • 查询级缓存（tenant/space/query 隔离）                                       │
│  • 并发背压（信号量）                                                         │
│  • build_search_workflow().run(ctx)                                          │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  检索工作流 SearchWorkflow（10 步）                                           │
│  1. conversation_context  2. query_rewrite  3. parallel_recall               │
│  4. sub_query_recall      5. attribute_filter  6. merge                      │
│  7. rerank                8. truncate        9. document_acl  10. score_stats│
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
          ┌───────────────────────────┼───────────────────────────┐
          ▼                           ▼                           ▼
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│ RAGFlow 适配层  │         │ UltraRAG 适配层 │         │ OpenMetadata MCP │
│ search_ragflow │         │ search_ultrarag │         │ search_om_mcp   │
│ (向量+关键词)   │         │ (向量检索)      │         │ (元数据检索)     │
└─────────────────┘         └─────────────────┘         └─────────────────┘
```

### 1.3 为什么这样设计？

| 设计选择 | 原因 |
|----------|------|
| **多源召回（RAGFlow + UltraRAG + MCP）** | 不同引擎擅长不同形态：向量适合语义、关键词适合术语、MCP 适合元数据/血缘；合并后既照顾「意思像」也照顾「词对上」，减少漏召。 |
| **Pipeline 可配置（fusion/rerank/query_rewrite）** | 不同业务（如 GOA vs 数字经济）或不同灰度阶段需要不同的融合权重、是否用模型重排、是否做子问拆分；用配置而不是写死，便于实验和按租户/namespace 切流。 |
| **先改写再召回（query_rewrite + conversation_context）** | 用户问法千奇百怪（「它」「上面那个」「高原头痛」）；先做指代补全和同义词/子问扩展，再查库，召回率更高。 |
| **融合后再重排（merge → rerank）** | 多源分数体系不一致，先按权重/RRF 融合成统一候选，再用一个重排模型（或词法）对「query–片段」相关性精排，保证 top 结果既多源又相关。 |
| **Namespace + Dataset 注册与 ACL** | 知识库按业务划分（如 kb.goa、kb.platform_common），谁能用哪个 dataset 由配置和 tenant/space 决定，避免越权访问和乱查。 |
| **检索与生成分离** | KB 只输出「相关片段 + 分数 + 元数据」，不直接生成自然段；生成由上层 Agent 和 System Prompt 控制，这样安全约束（禁止建议、优先红旗）可以在 Prompt 里明确写死，和检索结果一起约束模型。 |

---

## 二、以 GOA 为例：从原始文件到可检索知识

GOA（户外安全与训练知识库）是「分层知识 + 安全优先」的典型：**不是把一堆文档随便塞进去，而是按「角色」把知识分成好几层，再按固定顺序入库和召回**。下面说明：**文件怎么组织、怎么预处理、怎么分类、为什么这样做的**。

### 2.1 GOA 知识的 5 层结构（为什么分层？）

GOA 的原始资料被设计成 **5 层**，每一层在「回答时」的职责不同：

| 层 | 目录 | 内容形态 | 职责 | 为什么单独一层？ |
|----|------|----------|------|------------------|
| **1. Red Flag KB** | `21_redflag_kb/red_flags_v5.jsonl` | 98 条「红旗信号」 | 高风险症状一旦命中，必须优先处理、甚至覆盖普通建议 | 安全底线：胸痛、呼吸困难、意识改变等不能和「训练建议」平权，必须最先被看到。 |
| **2. Guardrail KB** | `22_guardrail_kb/`（hard_stop、escalation、refusal 模板） | 硬停止规则 + 升级规则 + 拒答话术 | 约束「什么绝对不能建议」、何时必须升级/拒答 | 防止模型在危险场景下仍输出「继续观察」「再试试」；需要成文的禁止项和升级条件。 |
| **3. Rule KB** | `20_rule_kb/rules_v5.jsonl` + `decision_trees_v5.json` | 200 条规则 + 24 棵决策树 | 可执行建议：条件 → 行动 → 禁止项 | 用户要的是「该怎么做」，不是泛泛科普；规则和决策树是结构化、可排序的「动作」来源。 |
| **4. Source KB** | `10_source_kb/*.md` | 30 份权威指南摘要（WMS/ACSM 等） | 背景解释、机制说明、证据来源 | 回答「为什么」、引用来源时用；优先级低于规则和红旗，避免用长文压过明确动作。 |
| **5. Router/Profile** | `23_router_config/`、`24_profile_schema/` | 路由配置、用户画像 schema | 先判断「这是哪类问题」「用户是谁」再选库 | 同一句「我头晕」在高温/高原/伤后恢复应走不同路由；先分流再查，避免误把急症当训练问题。 |

**总结**：分层是为了 **「安全优先、动作明确、解释在后」**。检索时我们会通过 **优先级分数（answer_priority_score）和属性（kb_layer/answer_priority）** 让红旗和护栏优先于普通规则，再优先于背景知识；而不是把所有内容混在一起只按相似度排序。

### 2.2 文件如何预处理（从 JSONL/JSON 到可被检索的文档）

原始规则和红旗是 **结构化数据**（JSONL/JSON），而 RAGFlow/UltraRAG 吃进去的是「文档」再切块、向量化。所以需要先把 **每一条规则/每一条红旗/每一棵决策树** 转成 **一篇篇短文**，再上传。

#### 2.2.1 规则（rules_v5.jsonl）

- **脚本**：`scripts/split_and_upload_goa.py`
- **做法**：每条 rule 一个独立文件（如 `rule_RULE_0001_heat.txt`），内容由 `format_rule_readable(rule)` 生成，例如：
  - 规则ID、模块、规则名称  
  - **条件**、**行动建议**  
  - **触发词**、**排除词**、**禁止输出**  
  - 优先级分数、适用人群、需要医疗升级、场景、风险标签、红旗信号  
- **为什么要转成「可读文本」？**  
  触发词、条件、行动、禁止项都写在正文里，这样 RAGFlow 做**向量切块**和**关键词检索**时都能命中；若只传 JSON，很多引擎对字段的利用不如自然句好。同时，同一份内容既可以被向量检索「语义相似」，也可以被关键词/BT25 命中「词匹配」，提高召回率。

#### 2.2.2 红旗（red_flags_v5.jsonl）

- **做法**：每条 red flag 一个文件（如 `flag_FLAG_0001_急救.txt`），内容由 `format_flag_readable(flag)` 生成：红旗ID、触发词、模块、严重程度、是否停止活动、升级处理、变体表述等。
- **目的**：和规则一样，让「胸痛」「呼吸困难」等词和同义词、严重程度、行动说明一起进入索引，便于**先于普通规则**被召回（配合后面的优先级和 System Prompt）。

#### 2.2.3 决策树（decision_trees_v5.json）

- **做法**：每棵树一个文件（如 `tree_heat_vs_hyponatremia.txt`），内容由 `format_tree_readable(key, tree)` 生成：入口问题、每个节点的「问题 → 是/否分支」、结果节点与行动/风险级别。
- **目的**：用户问「高温天不舒服是热病还是低钠」时，整棵树的问答链可以作为一篇文档被召回，模型能看到完整分流逻辑而不是单点规则。

#### 2.2.4 源文档（10_source_kb/*.md）

- **形态**：已经是 Markdown，每份是权威指南的**摘要**（非全文），带 Source ID、Domain、Scenario tags、Risk tags、Red flags、Actionability 等元数据。
- **处理**：直接按文件上传，由 RAGFlow 做分段和向量化；可选在 metadata 或 sidecar 里写上 `kb_layer=source`、`answer_priority=supporting`，便于检索后按层和优先级排序。

### 2.3 如何分类：目录 → 属性（kb_layer / answer_priority）

光「分层」不够，检索和排序时需要**知道这条内容属于哪一层、该占多大权重**。GOA 通过 **目录 + 上传时写入的 metadata** 做分类：

- **目录与属性的对应关系**（见 `services/kb-api/tools/batch_upload_local_uploads.py` 中的 `_infer_goa_attributes`）：

| 目录 | 推断属性 | 含义 |
|------|----------|------|
| `21_redflag_kb` | `kb_layer=red_flag`, `doc_type=red_flag_rule`, `answer_priority=highest` | 红旗层，排序时最高 |
| `22_guardrail_kb` | `kb_layer=guardrail`, `doc_type=guardrail_rule`, `answer_priority=high` | 护栏层 |
| `20_rule_kb` | `kb_layer=rule`, `doc_type=rule_set` 或 `decision_tree`, `answer_priority=medium` | 规则层 |
| `10_source_kb` | `kb_layer=source`, `doc_type=source_note`, `answer_priority=supporting` | 来源层，补充用 |

同时会写入 `kb_namespace=kb.goa`、`dataset_id=ds_goa_v1`、`goa_section=目录名` 等，方便：
- 检索时按 **dataset_ids** 只查 GOA；
- 需要时按 **attribute_filters** 只查某一层（如只查 red_flag）；
- 融合/重排时结合 **answer_priority** 或 chunk 内的 **answer_priority_score** 做排序。

**为什么要这样做？**  
因为 RAG 默认是按「相似度」排序的；我们要求「相似度高的里，红旗 > 规则 > 来源」。通过**显式属性和优先级字段**，可以在合并与重排阶段把「层」和「分数」一起考虑，避免把一篇长科普排在高分规则前面。

### 2.4 入库顺序为什么是：红旗 → 护栏 → 规则 → 源文档？

在 `batch_upload_local_uploads.py` 里，GOA 的入库顺序被固定为：

```text
21_redflag_kb → 22_guardrail_kb → 20_rule_kb → 10_source_kb
```

**原因**：

1. **RAGFlow/UltraRAG 内部**：同一 dataset 里文档先来后到、解析顺序可能影响 id 或内部处理；先入库「最重要的」层，便于排查和统计时优先看到红旗/护栏。
2. **语义与索引**：先建立高风险、高约束的小文档（红旗、护栏、规则），再建大而全的源文档，有利于向量空间里「安全相关」的表示更集中；实际召回时仍主要靠 **分数和优先级** 排序，顺序主要是工程和运维上的约定。
3. **评测与问题定位**：评测集里会先看「红旗是否命中」「禁止建议是否出现」；若顺序和分层一致，日志和统计更易读。

所以：**入库顺序是「先安全层、再规则层、最后背景层」的体现，和检索时的「优先级」设计一致**。

### 2.5 Chunk Schema V2：为什么按「决策职责」切块？

当前 GOA 还有一版更细的规范 **Chunk Schema V2**（`configs/chunk_schema_v2.yaml`），把知识块按 **决策职责** 分成 6 类，例如：

- **red_flag_signal**：只负责「快速命中高风险信号」  
- **red_flag_disambiguation**：同一信号在不同场景下怎么分流  
- **action_rule**：立即行动 + 禁止建议 + 升级条件  
- **scenario_pacing**：体能分配、场景化建议  
- **rehab_progression**：伤后恢复阶段规则  
- **source_explanation**：背景解释  

**为什么要这样切？**

- **按「职责」而不是按「段落」切**：同一段话里可能既有「信号」又有「行动」；拆成 signal + action 两块后，检索时可以**先命中 signal**（高优先级），再命中 **action**（具体怎么做），模型按块用，不会把「解释」和「动作」混在一起。
- **每块带 trigger_terms、negative_constraints、answer_priority_score**：召回时既能用向量又能用关键词，排序时明确谁优先、什么禁止说，减少模型「自由发挥」出危险建议。

迁移脚本 `scripts/migrate_to_chunk_v2.py` 就是把现有 200 条 rules、98 条 red_flags、24 棵决策树 **拆成** 这 6 类 chunk（如 403 个 V2 chunks），再通过 `upload_chunk_v2_to_ragflow.py` 生成 Markdown 上传；这样**检索结果里会带 chunk_type 和优先级**，上层 System Prompt 可以写死「先看 red_flag_signal，再看 action_rule……」等顺序。

### 2.6 GOA 小结：预处理与分类在解决什么问题？

| 环节 | 在做什么 | 解决的问题 |
|------|----------|------------|
| **分层（5 层）** | 红旗 / 护栏 / 规则 / 源文档 / 路由 | 安全优先、动作明确、解释在后；检索和生成时都有明确优先级。 |
| **预处理（拆分 + 可读化）** | JSONL/JSON → 每条/每棵一个文本文件，字段转成自然句 | 让向量和关键词都能命中「触发词、条件、行动、禁止项」，提高召回。 |
| **分类（目录 → 属性）** | 写 metadata：kb_layer、answer_priority、dataset_id、goa_section | 检索后可按层过滤、排序时让红旗/护栏优先于普通规则和来源。 |
| **入库顺序** | 红旗 → 护栏 → 规则 → 源文档 | 与「安全优先」一致，便于运维和评测。 |
| **Chunk Schema V2** | 按决策职责拆成 6 类 chunk，带 trigger/constraint/priority | 检索结果更细、更可控，便于 Prompt 规定「先用什么块、后用什么块」。 |

理解这些后，再看下面「请求入口 → 检索流水线 → 召回源 → 入库」的实现细节，就会知道**每一步是在为「查得准、排得对、用得安全」服务**。

---

## 三、请求入口与权限（实现细节）

### 3.1 暴露的 API

| 端点 | 用途 | 请求体 |
|------|------|--------|
| `POST /kb/search` | 内部/平台直接调用 | `SearchRequest`（query, dataset_ids, sources, topk, min_score, conversation_history 等） |
| `POST /kb/search/stream` | 流式返回，逐条 SSE 推送 item | 同上 |
| `POST /v1/search` | 对齐 grid-platform-mcp 的外部合同（如 geo-agent-runtime） | `ExternalSearchRequest`（query, kb_namespace, dataset_ids 可选, return_, sources 等） |

**代码位置**：`services/kb-api/app/api/http.py`

- `kb_search()`：接收 `SearchRequest`，调用 `run_search(req)`，打 Prometheus 指标（`KB_SEARCH_REQUESTS`, `KB_SEARCH_DURATION`, `KB_SEARCH_ITEMS_RETURNED`）。
- `v1_search()`：把 `kb_namespace` 转成默认 `dataset_ids`（通过 `_default_dataset_ids_for_namespace` 查 registry），把 `return_` 转成 `include_quote`/`quote_max_chars`，把 `conversation_history` 转成 `ConversationTurn` 列表，再组装成 `SearchRequest` 调用 `run_search()`。

### 3.2 run_search() 在做什么（search_service.py）

**核心文件**：`app/core/search_service.py` 的 `run_search(req)`。

1. **dataset 校验（SSOT）**  
   `validate_dataset_ids(req.dataset_ids)`：只允许在 `configs/datasets.yaml` 里已注册的 `dataset_id`，防止调用方乱传。

2. **多租户 ACL**  
   `enforce_dataset_acl(datasets, tenant_id, space_id)`：若 dataset 配置了 `grants: [{tenant_id, space_id}]`，当前请求的 tenant/space 必须匹配，否则拒绝。

3. **Pipeline 选择**  
   `select_pipeline(rctx, datasets)`：根据 `configs/pipelines.yaml` 的 `routing.rules`，按 tenant_id / namespace 等做灰度，决定用哪条 pipeline（如 `default_v1` / `exp_v2`）。选中的 pipeline 会通过 `set_pipeline(pipeline)` 写入上下文，后续 merge、rerank、query_rewrite 都会从 `get_pipeline()` 读配置。

4. **租户查询配额**  
   `get_quota_manager().check_query_allowed(tenant_id)`：若不通过会抛 `KBBackpressureError`。

5. **sources 与 MCP**  
   若 `sources` 包含 `mcp`，但请求里没有带 MCP 授权的 dataset，则从 `sources` 里去掉 `mcp`，避免无效调用。

6. **查询级缓存**  
   `make_search_cache_key(cache_payload)` 用 tenant_id、space_id、data_version、pipeline_id、query、dataset_ids、sources、topk、min_score、attribute_filters 等生成 key；`cached_search_get(key)` 命中则直接返回，否则执行检索后 `cached_search_set(key, resp)`。

7. **并发背压**  
   若配置了 `KB_MAX_CONCURRENT_SEARCHES`，用 `BoundedSemaphore` 限制同时执行的检索数，超时未拿到信号量则抛 `KBBackpressureError`。

8. **执行工作流**  
   `SearchContext(req, sources)` + `build_search_workflow().run(ctx)`，得到 `ctx.truncated_items` 和 `ctx.meta`，组装 `SearchResponse`。

9. **后续处理**  
   - `assess_grounding()`：对返回的 items 做引用支撑度评估，写入 `meta.grounding`。  
   - 写缓存、记配额、`audit_event("search", ...)`。

---

## 四、检索工作流（SearchWorkflow）逐步说明

**核心文件**：`app/core/search_workflow.py`。  
默认流水线由 `build_search_workflow()` 生成，共 10 个 `WorkflowStep`，顺序执行。

### Step 1：conversation_context（对话上下文）

- **作用**：多轮对话时，把用户当前句里的指代（「它」「上面那个」「继续」等）补全成可独立检索的 query。
- **实现**：`app/core/conversation.py` 的 `contextualize_query(query, conversation_history)`。
  - **rule_based**（默认）：用正则检测中英文指代（它/这个/that/tell me more 等），若命中则从 history 里用启发式抽「关键实体」（引号内、《书名》、4+ 字中文名词等），拼到 query 前面。
  - **llm**：把 history + 当前 query 发给 LLM，生成一句 standalone 的 contextualized query。
- **结果**：若发生改写，会把 `ctx.req.query` 替换成 `contextualized_query`，并在 `ctx.meta["conversation"]` 里记录 strategy、original、contextualized。

### Step 2：query_rewrite（查询改写）

- **作用**：扩展同义词、拆子问、或 LLM 改写，提高召回率。
- **实现**：`app/core/query_rewriter.py` 的 `rewrite_query(query)`。
  - 从环境变量或 pipeline 的 `query_rewrite` 读 `RewriteConfig`（enabled, strategies, llm_url 等）。
  - 按 `strategies` 顺序执行（可组合）：
    - **keyword_expand**：用内置 `_SYNONYM_MAP`（政策/制度、数字经济/数字化、什么是/定义 等）在 query 里找词并追加同义词，最多 `max_expansions` 个。
    - **sub_query**：用正则或简单启发把复合问句拆成多个短句（如「A 和 B 的区别」→ [「A」「B」「区别」]），得到 `sub_queries` 列表。
    - **hyde**：用 LLM 根据 query 生成「假设性文档」片段，再对这些片段做向量检索（需 LLM 配置）。
    - **llm**：直接把 query 交给 LLM 改写成更适合检索的一句。
  - 返回 `RewriteResult(original_query, rewritten_query, sub_queries, expansions, strategy_applied)`；若 `rewritten_query != original_query`，会更新 `ctx.req.query`，并在 `ctx.meta["query_rewrite"]` 中记录，同时把 `sub_queries` 放到 `ctx.meta["_sub_queries"]` 供 Step 4 使用。

### Step 3：parallel_recall（并行多源召回）

- **作用**：对当前 `ctx.req` 和 `ctx.sources`（ragflow / ultrarag / mcp）并行发起检索，结果合并到 `ctx.items`，错误收集到 `ctx.errors`，各源 meta 写入 `ctx.meta`。
- **实现**：  
  - 使用 `ThreadPoolExecutor(max_workers=min(3, len(sources)))`。  
  - 每个 source 一个 task：`search_ragflow(ctx.req)` / `search_ultrarag(ctx.req)` / `search_om_mcp(ctx.req)`。  
  - 各适配器返回 `(List[SearchItem], List[str] errors, Dict meta)`，items 合并，errors 合并，meta 按 source 名存。

### Step 4：sub_query_recall（子查询补召）

- **作用**：若 Step 2 产生了多个 `sub_queries`，对每个子查询再召一轮（目前仅对 ragflow），把未在 `ctx.items` 中出现过的 chunk 追加进去，避免复杂问句只用一个改写句遗漏要点。
- **实现**：从 `ctx.meta["_sub_queries"]` 取列表，对前 3 个子查询用 `ctx.req` 的副本（query 换成子查询，topk 用一半）调 `search_ragflow(sub_req)`，按 `(doc_id, chunk_id)` 去重后追加到 `ctx.items`。

### Step 5：attribute_filter（属性过滤）

- **作用**：按 `req.attribute_filters`（key-value）过滤 items。若 item 的 payload 里没有 attributes，且来源是 ragflow/ultrarag，会用 `get_repository().get_file_by_document(...)` 从本地元数据索引补全再过滤。
- **实现**：`_apply_attribute_filters(ctx.items, ctx.req.attribute_filters)`，结果写入 `ctx.filtered_items`。

### Step 6：merge（融合与去重）

- **作用**：多源结果融合、去重、同文档 collapse、相邻 chunk 抑制、quote 前缀去重，得到有序的 `ctx.merged_items`。
- **实现**：`app/core/merge.py`。  
  - **fuse_inplace**：按 pipeline 的 `fusion.per_source_topk_multiplier` 对每个 source 取 top (topk × multiplier)，用 `source_weights` 对 score 加权，再用 RRF 或加权平均（alpha）做融合，得到带新 score 的候选列表。  
  - **merge_items**：  
    - 按 `hash` 或 `source:doc_id:chunk_id` 去重。  
    - **doc-level collapse**：同一文档最多保留 `max_per_doc` 条，按 score 留高的。  
    - **相邻 chunk 抑制**：同文档内 chunk_order 相邻且间隔 ≤ `adjacent_chunk_gap` 的只保留最高分的一条。  
    - **quote 指纹去重**：quote 前缀（前 80 字符或配置的 `quote_prefix_chars`）相同的只保留一条。  
  - 结果写入 `ctx.merged_items`，融合/合并的统计写入 `ctx.meta["fusion"]` / `ctx.meta["merge_detail"]`。

### Step 7：rerank（重排）

- **作用**：对 `ctx.merged_items` 做二次排序，提升 top 结果相关性。
- **实现**：`app/core/rerank.py` 的 `rerank_items(req, ctx.merged_items)`。  
  - **off**：不重排，直接返回。  
  - **lexical**（默认 baseline）：基于 token 切分（CJK 单字/英文词）和短语匹配，对 query 与 item 的 title+quote 做重叠度打分，再与原始 score 按 `alpha` 混合：`final = alpha * orig + (1-alpha) * rerank`。  
  - **model**：调用外部 rerank 服务，支持多种 API 格式：  
    - **tei**（BGE 等）：POST `/rerank`，body `{query, texts}`。  
    - **cohere**：POST `/v2/rerank`，body `{query, documents, top_n}`。  
    - **jina**：POST `/v1/rerank`。  
    - **dashscope**：阿里云百炼 qwen3-rerank / gte-rerank-v2，POST `.../text-rerank`，body `{model, input: {query, documents}}`。  
  - 配置来自环境变量或 pipeline 的 `rerank`（mode, alpha, max_items, model_url, model_name 等）。重排后写回 `ctx.merged_items`，并在 `ctx.meta["rerank"]` 记录 mode、applied 等。

### Step 8：truncate（截断）

- **作用**：按 `req.topk` 截断，得到最终返回的列表。
- **实现**：`ctx.truncated_items = ctx.merged_items[: req.topk]`。

### Step 9：document_acl（文档级 ACL）

- **作用**：按当前请求的 actor、user_roles、user_id 做文档级权限过滤，去掉无权限的 item。
- **实现**：`filter_by_document_acl(item_dicts, actor, user_roles, user_id)`，从 `ctx.truncated_items` 里剔除无权限项，并在 `ctx.meta["document_acl"]` 记录 before/after/removed。

### Step 10：score_stats（统计）

- **作用**：汇总耗时、各步数量、分数分布、pipeline 信息，便于观测与灰度对比。
- **实现**：计算 `elapsed_ms`、pre_merge_count、filtered_count、returned_count、error_count、scores(min/max/avg)，写入 `ctx.meta["merge"]`；若存在 pipeline，写入 `ctx.meta["pipeline"]`（id、description、fusion、rerank 等）。

---

## 五、召回源适配器（如何请求向量/检索服务）

### 5.1 RAGFlow 适配层（app/adapters/ragflow.py）

- **职责**：调用 RAGFlow 的检索 API，把响应归一化成 KB 统一的 `SearchItem` 列表。
- **配置**：环境变量（如 `RAGFLOW_BASE_URL`, `RAGFLOW_USER`, `RAGFLOW_PASSWORD`, `RAGFLOW_TOKEN`）及 `RAGFLOW_DATASET_MAP_PATH`（YAML：namespace/dataset 到 RAGFlow dataset id 的映射）。
- **检索路径**：  
  - 优先使用 `/api/v1/retrieval`（支持多 dataset_ids）。  
  - 或按 dataset 分别调 `/api/v1/datasets/{dataset_id}/search`（兼容旧版）。  
- **请求参数**：query、dataset_ids、top_k（会乘以 `KB_RAGFLOW_RECALL_MULTIPLIER` 做候选放大）、similarity_threshold、include_content、keyword 等；若 pipeline 开启 `ragflow.hybrid_enabled`，会同时发向量+关键词。
- **响应解析**：从返回的 JSON 里用多种 key 兜底（DOC_ID_KEYS, CHUNK_ID_KEYS, SCORE_KEYS, QUOTE_KEYS 等）取出 doc_id、chunk_id、score、content/quote、title、uri；score 用 `normalize_score`/`normalize_distance` 归一化到 0–1；组装成 `SearchItem(source="ragflow", kb_namespace, dataset_id, doc_id, chunk_id, score, title, uri, quote, payload=...)`。
- **容错**：支持熔断、重试（见 `core/` 中的 circuit_breaker、retry_call）、Prometheus 指标（如 `KB_UPSTREAM_REQUESTS`, `KB_UPSTREAM_DURATION`）。

### 5.2 UltraRAG 适配层（app/adapters/ultrarag.py）

- **职责**：调用 UltraRAG 的检索接口（HTTP 或 MCP），返回 `SearchItem` 列表。
- **配置**：环境变量 + `configs/ultrarag_dataset_map.yaml`（内部 dataset_id → UltraRAG collection 名）。
- **实现要点**：与 RAGFlow 类似，请求参数映射、响应多字段兜底、分数归一化、熔断/重试/指标，保证返回结构与 RAGFlow 一致，便于 merge 层统一处理。

### 5.3 OpenMetadata MCP 适配层（app/adapters/om_mcp.py）

- **职责**：通过 MCP 协议调用 OpenMetadata 的元数据检索（如表、列、血缘），用于「结构化元数据」检索，与向量检索互补。
- **实现**：按 MCP 规范发 `search_metadata` 等请求，把返回的元数据记录转成 `SearchItem`（source="mcp", entity_type, fqn 等放在 payload），便于与 ragflow/ultrarag 的结果一起参与融合和重排。

---

## 六、Pipeline 与配置（pipelines.yaml）

**文件**：`services/kb-api/configs/pipelines.yaml`。

- **pipelines**：每个 pipeline 有 `id`、`description`，以及：
  - **fusion**：per_source_topk_multiplier、alpha、source_weights、max_per_doc、quote_prefix_chars、adjacent_chunk_gap、doc_collapse。
  - **rerank**：mode（off/lexical/model）、alpha、max_items，若 mode=model 还有 model_url、model_name 等。
  - **ragflow**：如 hybrid_enabled。
  - **query_rewrite**（若在 pipeline 里配置）：enabled、strategies 等。
- **routing**：`default_pipeline` + `rules`。每条 rule 的 `match` 可写 tenant_id、namespace 等，命中则用对应 `pipeline`，并可设 `rollout` 做灰度。

**使用方式**：`pipeline_registry.select_pipeline(rctx, datasets)` 根据当前请求上下文和 dataset 列表选出一个 pipeline，之后 `get_pipeline()` 在 merge、rerank、query_rewriter 等处被调用，读取该 pipeline 的配置，实现「按租户/namespace 用不同融合和重排策略」。

---

## 七、Namespace 与 Dataset 注册（registry）

**文件**：`configs/namespaces.yaml`、`configs/datasets.yaml`。  
**代码**：`app/core/registry.py`。

- **NamespaceDef**：name、description。
- **DatasetDef**：dataset_id、namespace、title、source_uri、status（active/disabled/deleted）、grants（(tenant_id, space_id) 列表，空表示不限制）。
- **load_registry**：解析 YAML，得到 namespaces 与 datasets 字典；`get_registry_cached()` 带缓存。
- **validate_dataset_ids**：只接受在 datasets 里且 status=active 的 dataset_id。
- **enforce_dataset_acl**：若 dataset 的 grants 非空，则当前请求的 tenant_id、space_id 必须在某条 grant 中（space_id 可用 "*" 表示任意空间）。
- **get_mcp_dataset_id**：返回配置为 MCP 使用的 dataset_id（用于决定是否允许走 mcp source）。

这样，**谁能在哪个 namespace 下查哪些 dataset** 完全由配置决定，实现多租户与多 KB 隔离。

---

## 八、入库流水线（文件如何进入 RAG）

### 8.1 入口与状态

- 上传与任务创建在 **files_api** 等接口中：用户上传文件或指定本地路径，创建 `FileRecord`、`FileVersionRecord` 和 `IngestJobRecord`，状态机：PENDING → RUNNING → READY（或 DEAD）。
- 实际执行入库的是 **ingest worker**（`app/ingest/worker.py`）：从 repository 领取 job，按 engine（ragflow/ultrarag）调对应 adapter 的上传与解析接口，轮询解析状态，成功后回写 version 状态为 READY，失败则重试或进入死信。

### 8.2 入库工作流（app/ingest/workflow.py）

- **IngestWorkflow**：可插拔步骤链，默认包含治理步骤，例如：
  - **pre_clean_pdf**：对 PDF 做简单预清洗（占位，可扩展 OCR 修正、去页眉页脚）。
  - **normalize_text**：对 txt/md/json 等做换行和控制字符标准化。
  - **normalize_metadata**：补齐平台标准 metadata 字段（doc_type、source、version、dataset_id、security_level 等）。
  - **verify_ready**：入库前检查（文件大小、格式、metadata 完整性）。
  - **ingest**：调用具体 engine 的上传与解析（见下）。
- **IngestContext**：携带 job、file_record、file_version、file_path、normalized_attributes、document_ids、governance_warnings/errors 等，在各步骤间传递。

### 8.3 Worker 执行逻辑（app/ingest/worker.py）

- 根据 job 的 `ingest_engine` 选择 **ingest_ragflow_file** 或 **ingest_ultrarag_file**。
- **RAGFlow**：上传文件到对应 dataset，轮询解析状态（poll_interval_sec、poll_max_attempts），解析完成后 RAGFlow 会做切块、向量化、建索引；KB 侧只记录 document_id 与状态。
- **UltraRAG**：同理，通过其 HTTP/MCP 接口上传并触发建索引。
- **增量/去重**：若启用了基于内容的变更检测（如 SHA256），worker 中可调用 `should_skip_reindex`（与 `core/versioning.py` 配合），内容未变则跳过本次解析，直接标记 READY。
- **重试**：对 408/409/425/429/5xx 等做指数退避重试，对 4xx 部分码（如 400/401/403/404/422）视为致命错误不重试；失败超过次数可写入死信表并告警（webhook/slack/email 可配置）。

### 8.4 数据流小结

```
上传/指定文件 → FileRecord + FileVersion + IngestJob
       → Worker 领取 Job
       → IngestWorkflow.run(ctx)：pre_clean → normalize_text → normalize_metadata → verify_ready
       → ingest_ragflow_file / ingest_ultrarag_file（上传 + 触发解析 + 轮询）
       → 回写 FileVersion.status = READY，RAGFlow/UltraRAG 内已有向量索引
       → 后续 kb.search 时，由 RAGFlow/UltraRAG 适配层请求其检索 API 得到 chunks
```

---

## 九、缓存、审计与可观测性

- **缓存**：`app/core/cache.py`。查询级缓存 key 包含 tenant、space、data_version、pipeline、query、dataset_ids、sources、topk、min_score、attribute_filters 等；若启用多级缓存（如 L1+L2 Redis），由 `core/cache_consistency.py` 等模块负责失效策略。
- **审计**：`audit_event("search", resource_type="dataset", resource_id=..., detail={...})` 记录每次检索的 query_len、topk、results、pipeline、sources 等，便于审计与排查。
- **指标**：Prometheus：`KB_SEARCH_REQUESTS`（按 tenant、kb_namespace、status）、`KB_SEARCH_DURATION`、`KB_SEARCH_ITEMS_RETURNED`；上游调用有 `KB_UPSTREAM_REQUESTS`、`KB_UPSTREAM_DURATION` 等，便于看各源延迟与错误率。
- **B3/Trace**：request_id、trace_id、actor、tenant_id、space_id、domain、agent_id、run_id 等写入 `ctx.meta["audit"]`，与分布式追踪集成。

---

## 十、小结表

| 部分 | 实现要点 | 主要文件 |
|------|----------|----------|
| 请求入口 | /kb/search、/v1/search → run_search；dataset 校验、ACL、pipeline、缓存、背压 | http.py, search_service.py |
| 对话感知 | 指代消解 + 实体抽取或 LLM 生成 standalone query | conversation.py |
| 查询改写 | keyword_expand / sub_query / hyde / llm 可组合 | query_rewriter.py |
| 多源召回 | 并行 ragflow + ultrarag + mcp，统一 SearchItem | search_workflow.py, adapters/*.py |
| 子查询补召 | 对 sub_queries 再召 ragflow，去重合并 | search_workflow.py |
| 属性过滤 | attribute_filters + 本地元数据兜底 | search_workflow.py, merge.py 前 |
| 融合与去重 | 多源加权 + RRF/alpha、去重、doc collapse、相邻抑制、quote 去重 | merge.py |
| 重排 | lexical 或 model（tei/cohere/jina/dashscope） | rerank.py |
| Pipeline | 按租户/namespace 选 pipeline，控制 fusion/rerank/query_rewrite | pipeline_registry.py, pipelines.yaml |
| Namespace/Dataset | 注册表 + ACL grants | registry.py, namespaces.yaml, datasets.yaml |
| 入库 | 治理工作流 + ragflow/ultrarag 上传与解析 + 轮询 + 重试/死信 | workflow.py, worker.py, ingest/*.py |

以上即当前 RAG 系统各部分的实现方式与数据流。若要对某一层做扩展（例如新召回源、新 rerank 模型），只需实现对应接口并接入相应步骤即可。  
**对不熟悉 RAG 的读者**：建议先读「零」和「一」建立整体图景，再读「二」理解 GOA 的预处理与分类，最后按需查阅「三」以后的实现细节。
