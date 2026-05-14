# KB 平台级评测（离线回归 + 发布门禁）

把 `kb.search` 和 `/invoke` 的质量变成 **可量化、可回归、可门禁** 的工程闭环。

## 1) 两种评测模式

### 检索质量评测（默认）

```bash
python evals/run_eval.py \
  --base-url http://127.0.0.1:18080 \
  --input evals/fixtures/digital_economy_queries.jsonl \
  --k 1,3,5 \
  --check-thresholds \
  --output-json evals/reports/latest_search.json
```

### /invoke 业务评测

```bash
python evals/run_eval.py \
  --mode invoke \
  --base-url http://127.0.0.1:18080 \
  --input evals/fixtures/digital_economy_invoke.jsonl \
  --check-thresholds \
  --output-json evals/reports/latest_invoke.json
```

## 2) 数据格式（JSONL）

### 检索用例

```json
{
  "id": "de_q_001",
  "query": "数据资产管理运营平台技术白皮书主要讲了什么",
  "category": "whitepaper",
  "dataset_ids": ["ds_digital_economy_v1"],
  "sources": ["ragflow"],
  "topk": 5,
  "relevant": [
    {"dataset_id": "ds_digital_economy_v1", "doc_id": "doc_xxx"}
  ]
}
```

### /invoke 用例

```json
{
  "id": "de_inv_001",
  "query": "什么是数据要素",
  "category": "definition",
  "invoke_payload": {"prompt_version": "v1"}
}
```

`category` 区分题目类型：`definition` / `institution` / `policy` / `whitepaper` / `summary`。

## 3) 检索质量指标

| 指标 | 含义 |
|------|------|
| **Recall@K** | TopK 里命中任一 relevant 即算命中 |
| **MRR@K** | Relevant 的首个命中位置 1/rank |
| **NDCG@K** | 按命中位置折扣的增益 |
| **Top1DocHit** | Top1 是否直接命中目标文档 |
| **DocDiversity@K** | TopK 内不同文档占比 |
| **DuplicateDocRate@K** | TopK 内重复文档占比（越低越好） |
| **AdjacentChunkRate@K** | 同文档相邻 chunk 占比（越低说明去冗越好） |
| **CrossDocCitationRate** | 跨文档证据覆盖率 |

## 4) 业务质量指标（/invoke）

| 指标 | 含义 |
|------|------|
| **InvokeOkRate** | status=ok 成功率 |
| **Citations>=2 Rate** | citations 数量 >=2 的问题占比 |
| **Citations>=3 Rate** | citations 数量 >=3 的问题占比 |
| **DomainResultCompleteRate** | domain_result 具有 type+data 的完整率 |
| **Latency P50/P95** | 响应延迟分位数 |

## 5) 验收门槛（发布门禁）

默认门槛内置于 `run_eval.py`，也可通过 `--thresholds thresholds.json` 自定义：

```json
{
  "top1_doc_hit_min": 0.85,
  "recall_at_3_min": 0.80,
  "duplicate_doc_rate_at_5_max": 0.30,
  "adjacent_chunk_rate_at_5_max": 0.40,
  "invoke_ok_rate_min": 0.95,
  "citations_gte2_rate_min": 0.70,
  "latency_p95_max_ms": 5000
}
```

`--check-thresholds` 启用后，未达标会输出 `[FAIL]` 并返回 exit code 1，可接入 CI/CD。

## 6) 数字经济验收集

`fixtures/digital_economy_queries.jsonl` 共 30 题，覆盖五大类型：

| 类型 | 数量 | 典型问题 |
|------|------|----------|
| 定义类 (definition) | 7 | 数据要素的定义、数据资产评估方法 |
| 制度类 (institution) | 6 | 统计调查制度调查对象、时空数据安全要求 |
| 政策类 (policy) | 8 | 数据二十条、数据产权制度核心原则 |
| 白皮书类 (whitepaper) | 4 | 白皮书主要内容、质量评价维度 |
| 摘要/要点类 (summary) | 5 | 核心要点归纳、关键要点总结 |
