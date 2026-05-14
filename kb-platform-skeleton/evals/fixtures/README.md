# 评测 Fixtures

## 文件说明

| 文件 | 用途 | 格式 |
|------|------|------|
| `queries.jsonl` | 通用检索评测用例（占位） | 检索 JSONL |
| `digital_economy_queries.jsonl` | 数字经济域检索评测（30题） | 检索 JSONL |
| `digital_economy_invoke.jsonl` | 数字经济域 /invoke 评测（10题） | Invoke JSONL |

## 检索用例格式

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

## /invoke 用例格式

```json
{
  "id": "de_inv_001",
  "query": "什么是数据要素",
  "category": "definition",
  "invoke_payload": {"prompt_version": "v1"}
}
```

## 题目分类

- **definition**: 定义类（概念解释、术语定义）
- **institution**: 制度类（管理制度、调查制度）
- **policy**: 政策类（意见、办法、条例）
- **whitepaper**: 白皮书类（技术白皮书内容）
- **summary**: 摘要/要点类（总结归纳）

## 新增用例规范

1. 每条用例必须有唯一 `id`
2. 必须标注 `category`
3. 检索用例必须提供 `relevant` 标注（至少一个 doc_id）
4. 建议每个 category 至少 5 题
