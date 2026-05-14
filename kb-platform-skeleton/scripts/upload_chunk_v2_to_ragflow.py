#!/usr/bin/env python3
"""V2 Chunk 批量入库 RAGFlow — 将 40_chunk_v2/ 下的 JSONL 文件拆成独立文档并上传。

每个 chunk 生成一个独立的 Markdown 文档上传到 RAGFlow，文件名为 chunk_id。
文档包含结构化 YAML front matter（chunk 元数据）和正文（text 字段）。

用法:
  python scripts/upload_chunk_v2_to_ragflow.py [--dry-run] [--chunk-type TYPE]
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

try:
    import requests
except ImportError:
    print("需要 requests 库: pip install requests")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent.parent
V2_DIR = BASE_DIR / "_local_uploads" / "goa" / "40_chunk_v2"
STAGING_DIR = BASE_DIR / "_local_uploads" / "goa" / "41_chunk_v2_docs"

RAGFLOW_HOST = os.getenv("RAGFLOW_HOST_URL", "http://117.50.192.90:8080")
RAGFLOW_API_KEY = os.getenv("RAGFLOW_API_KEY", "")
DATASET_ID = os.getenv("RAGFLOW_GOA_V2_DATASET_ID", "")

CHUNK_TYPE_FILES = {
    "red_flag_signal": "red_flag_signals.jsonl",
    "red_flag_disambiguation": "red_flag_disambiguations.jsonl",
    "action_rule": "action_rules.jsonl",
    "scenario_pacing": "scenario_pacing.jsonl",
    "rehab_progression": "rehab_progressions.jsonl",
    "source_explanation": "source_explanations.jsonl",
}

PRIORITY_ORDER = [
    "red_flag_signal",
    "red_flag_disambiguation",
    "action_rule",
    "scenario_pacing",
    "rehab_progression",
    "source_explanation",
]


def chunk_to_markdown(chunk: Dict) -> str:
    """将一个 V2 chunk 转为带 YAML front matter 的 Markdown 文档。"""
    chunk_type = chunk.get("chunk_type", "unknown")
    chunk_id = chunk.get("chunk_id", "unknown")
    title = chunk.get("title", chunk_id)
    module = chunk.get("module", "")
    priority = chunk.get("answer_priority_score", 50)
    text = chunk.get("text", "")

    lines = [
        "---",
        f"chunk_id: {chunk_id}",
        f"chunk_type: {chunk_type}",
        f"module: {module}",
        f"answer_priority_score: {priority}",
    ]

    if chunk.get("requires_medical_escalation"):
        lines.append("requires_medical_escalation: true")
    if chunk.get("stop_activity"):
        lines.append("stop_activity: true")

    trigger_terms = chunk.get("trigger_terms", [])
    if trigger_terms:
        lines.append(f"trigger_terms: {json.dumps(trigger_terms, ensure_ascii=False)}")

    exclude_terms = chunk.get("exclude_terms", [])
    if exclude_terms:
        lines.append(f"exclude_terms: {json.dumps(exclude_terms, ensure_ascii=False)}")

    risk_tags = chunk.get("risk_tags", [])
    if risk_tags:
        lines.append(f"risk_tags: {json.dumps(risk_tags, ensure_ascii=False)}")

    source_ids = chunk.get("source_doc_ids", [])
    if source_ids:
        lines.append(f"source_doc_ids: {json.dumps(source_ids, ensure_ascii=False)}")

    lines.append("---")
    lines.append("")
    lines.append(f"# {title}")
    lines.append("")

    # 类型特定内容
    if chunk_type == "red_flag_signal":
        lines.append(f"**信号**: {chunk.get('canonical_term', '')}")
        lines.append(f"**严重程度**: {chunk.get('severity', '')}")
        synonyms = chunk.get("synonyms", [])
        if synonyms:
            lines.append(f"**同义词**: {'、'.join(synonyms)}")
        lines.append("")

    elif chunk_type == "red_flag_disambiguation":
        lines.append(f"**信号**: {chunk.get('canonical_term', '')}")
        lines.append("")
        routes = chunk.get("scenario_routes", [])
        for r in routes:
            ctx = "、".join(r.get("if_context", []))
            lines.append(f"- 若涉及 [{ctx}] → **{r.get('module', '')}** → {r.get('first_action', '')}")
        lines.append("")

    elif chunk_type == "action_rule":
        lines.append(f"**条件**: {chunk.get('condition', '')}")
        lines.append("")
        actions = chunk.get("immediate_action", [])
        if actions:
            lines.append("**立即行动**:")
            for a in actions:
                lines.append(f"1. {a}")
        donts = chunk.get("do_not_do", [])
        if donts:
            lines.append("")
            lines.append("**禁止事项**:")
            for d in donts:
                lines.append(f"- ⚠️ {d}")
        thresholds = chunk.get("escalation_threshold", [])
        if thresholds:
            lines.append("")
            lines.append("**升级条件**:")
            for t in thresholds:
                lines.append(f"- {t}")
        lines.append("")

    elif chunk_type == "scenario_pacing":
        inputs = chunk.get("inputs", {})
        if inputs:
            lines.append("**场景参数**:")
            for k, v in inputs.items():
                lines.append(f"- {k}: {v}")
        recs = chunk.get("recommendation", [])
        if recs:
            lines.append("")
            lines.append("**建议**:")
            for r in recs:
                lines.append(f"- {r}")
        watch = chunk.get("watch_items", [])
        if watch:
            lines.append("")
            lines.append(f"**监测项**: {'、'.join(watch)}")
        stops = chunk.get("stop_conditions", [])
        if stops:
            lines.append("")
            lines.append("**停止条件**:")
            for s in stops:
                lines.append(f"- {s}")
        lines.append("")

    elif chunk_type == "rehab_progression":
        lines.append(f"**伤病**: {chunk.get('injury', '')}")
        lines.append(f"**阶段**: {chunk.get('stage', '')}")
        lines.append(f"**当前状态**: {chunk.get('status', '')}")
        prules = chunk.get("progression_rule", [])
        if prules:
            lines.append("")
            lines.append("**恢复规则**:")
            for p in prules:
                lines.append(f"- {p}")
        rollbacks = chunk.get("rollback_conditions", [])
        if rollbacks:
            lines.append("")
            lines.append("**回退条件**:")
            for r in rollbacks:
                lines.append(f"- {r}")
        overrides = chunk.get("red_flag_override", [])
        if overrides:
            lines.append("")
            lines.append("**红旗覆盖**:")
            for o in overrides:
                lines.append(f"- ⚠️ {o}")
        lines.append("")

    elif chunk_type == "source_explanation":
        lines.append(f"**摘要**: {chunk.get('summary', '')}")
        lines.append(f"**使用场景**: {chunk.get('use_case', '')}")
        lines.append("")

    # 核心文本
    if text:
        lines.append("---")
        lines.append("")
        lines.append(text)

    nc = chunk.get("negative_constraints", [])
    if nc:
        lines.append("")
        lines.append("**约束**:")
        for c in nc:
            lines.append(f"- {c}")

    return "\n".join(lines)


def generate_staging_docs(chunk_types: Optional[List[str]] = None) -> List[Dict]:
    """生成 staging 目录下的 Markdown 文档。"""
    STAGING_DIR.mkdir(parents=True, exist_ok=True)

    types_to_process = chunk_types or PRIORITY_ORDER
    docs = []

    for ct in types_to_process:
        fname = CHUNK_TYPE_FILES.get(ct, "")
        fpath = V2_DIR / fname
        if not fpath.exists():
            print(f"  跳过 {ct}: {fpath} 不存在")
            continue

        ct_dir = STAGING_DIR / ct
        ct_dir.mkdir(parents=True, exist_ok=True)

        with open(fpath) as f:
            for line in f:
                if not line.strip():
                    continue
                chunk = json.loads(line)
                chunk_id = chunk.get("chunk_id", "unknown")
                md_content = chunk_to_markdown(chunk)

                safe_id = chunk_id.replace("/", "_").replace(" ", "_")
                doc_path = ct_dir / f"{safe_id}.md"
                with open(doc_path, "w", encoding="utf-8") as df:
                    df.write(md_content)

                docs.append({
                    "chunk_id": chunk_id,
                    "chunk_type": ct,
                    "path": str(doc_path),
                    "priority": chunk.get("answer_priority_score", 50),
                })

    return docs


def upload_to_ragflow(docs: List[Dict], dry_run: bool = False) -> Dict:
    """上传 staging 目录下的文档到 RAGFlow。"""
    if not RAGFLOW_API_KEY or not DATASET_ID:
        print("⚠️  未配置 RAGFLOW_API_KEY 或 RAGFLOW_GOA_V2_DATASET_ID，跳过上传")
        print("   设置环境变量后重新运行:")
        print("   export RAGFLOW_API_KEY=your_key")
        print("   export RAGFLOW_GOA_V2_DATASET_ID=your_dataset_id")
        return {"uploaded": 0, "failed": 0, "skipped": len(docs)}

    headers = {"Authorization": f"Bearer {RAGFLOW_API_KEY}"}
    stats = {"uploaded": 0, "failed": 0, "skipped": 0}

    existing_docs = set()
    try:
        resp = requests.get(
            f"{RAGFLOW_HOST}/api/v1/datasets/{DATASET_ID}/documents",
            headers=headers,
            params={"page": 1, "page_size": 1000},
            timeout=30,
        )
        if resp.ok:
            data = resp.json().get("data", {})
            for doc in data.get("docs", []):
                existing_docs.add(doc.get("name", ""))
    except Exception as e:
        print(f"⚠️  获取已有文档列表失败: {e}")

    for doc in docs:
        fname = Path(doc["path"]).name
        if fname in existing_docs:
            stats["skipped"] += 1
            continue

        if dry_run:
            print(f"  [DRY] 将上传: {fname} (priority={doc['priority']})")
            stats["uploaded"] += 1
            continue

        try:
            with open(doc["path"], "rb") as fh:
                files = {"file": (fname, fh, "text/markdown")}
                resp = requests.post(
                    f"{RAGFLOW_HOST}/api/v1/datasets/{DATASET_ID}/documents",
                    headers=headers,
                    files=files,
                    timeout=120,
                )
            if resp.ok:
                stats["uploaded"] += 1
                if stats["uploaded"] % 20 == 0:
                    print(f"  已上传 {stats['uploaded']} 文档...")
            else:
                stats["failed"] += 1
                print(f"  ❌ {fname}: {resp.status_code}")
        except Exception as e:
            stats["failed"] += 1
            print(f"  ❌ {fname}: {e}")

        time.sleep(0.1)

    return stats


def main():
    parser = argparse.ArgumentParser(description="V2 Chunk 上传到 RAGFlow")
    parser.add_argument("--dry-run", action="store_true", help="仅生成文档，不实际上传")
    parser.add_argument("--chunk-type", type=str, help="仅处理指定的 chunk 类型")
    args = parser.parse_args()

    types = [args.chunk_type] if args.chunk_type else None

    print("=" * 60)
    print("V2 Chunk → RAGFlow Upload")
    print("=" * 60)

    print("\n[1] 生成 Markdown 文档...")
    docs = generate_staging_docs(types)
    print(f"    生成 {len(docs)} 个文档")

    by_type = {}
    for d in docs:
        ct = d["chunk_type"]
        by_type[ct] = by_type.get(ct, 0) + 1
    for ct, count in sorted(by_type.items()):
        print(f"    {ct}: {count}")

    print(f"\n[2] 上传到 RAGFlow...")
    stats = upload_to_ragflow(docs, dry_run=args.dry_run)

    print(f"\n{'=' * 60}")
    print(f"完成!")
    print(f"  上传: {stats['uploaded']}")
    print(f"  跳过: {stats['skipped']}")
    print(f"  失败: {stats['failed']}")
    print(f"  文档目录: {STAGING_DIR}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
