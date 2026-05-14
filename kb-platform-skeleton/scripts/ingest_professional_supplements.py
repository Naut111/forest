#!/usr/bin/env python3
"""专业资料补充 → V2 Chunk 自动转换与入库。

读取 50_professional_supplements/ 下的 Markdown 文档，
解析其结构化元数据和内容，自动拆分为 V2 chunk，
并追加到 40_chunk_v2/ 目录。

用法:
  python scripts/ingest_professional_supplements.py [--dry-run]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
SUPPLEMENTS_DIR = BASE_DIR / "_local_uploads" / "goa" / "50_professional_supplements"
V2_OUTPUT_DIR = BASE_DIR / "_local_uploads" / "goa" / "40_chunk_v2"


def parse_supplement_doc(path: Path) -> Dict[str, Any]:
    """解析一份专业资料 Markdown 文档。"""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")

    doc: Dict[str, Any] = {
        "file": path.name,
        "title": "",
        "source": "",
        "year": "",
        "module": "",
        "chunk_types": [],
        "risk_level": "",
        "sections": {},
    }

    current_section = "_header"
    section_lines: Dict[str, List[str]] = {"_header": []}

    for line in lines:
        if line.startswith("# ") and not doc["title"]:
            doc["title"] = line[2:].strip()
            continue

        meta_match = re.match(r"^- (Source|Year|Module|Chunk Types|Risk Level):\s*(.+)$", line)
        if meta_match:
            key = meta_match.group(1).lower().replace(" ", "_")
            val = meta_match.group(2).strip()
            if key == "chunk_types":
                doc[key] = [t.strip() for t in val.split(",")]
            else:
                doc[key] = val
            continue

        if line.startswith("## "):
            current_section = line[3:].strip()
            section_lines[current_section] = []
            continue

        if current_section in section_lines:
            section_lines[current_section].append(line)
        else:
            section_lines[current_section] = [line]

    doc["sections"] = {k: "\n".join(v).strip() for k, v in section_lines.items() if v}
    return doc


def doc_to_chunks(doc: Dict[str, Any]) -> List[Dict]:
    """将解析后的文档转为 V2 chunks。"""
    chunks = []
    module = doc.get("module", "unknown")
    title = doc.get("title", "")
    source = doc.get("source", "")
    file_stem = Path(doc.get("file", "")).stem

    # 从"关键规则"部分提取 action_rule
    rules_text = doc["sections"].get("关键规则", "")
    if rules_text:
        rules = [line.strip() for line in rules_text.split("\n")
                 if line.strip() and re.match(r"^\d+\.", line.strip())]

        if rules:
            actions = [re.sub(r"^\d+\.\s*", "", r) for r in rules]
            chunk = {
                "chunk_id": f"supp_{file_stem}_action",
                "chunk_type": "action_rule",
                "title": f"{title} — 关键规则",
                "module": module,
                "condition": doc["sections"].get("核心内容", "")[:100],
                "immediate_action": actions,
                "do_not_do": [],
                "escalation_threshold": [],
                "trigger_terms": _extract_trigger_terms(title, rules_text),
                "exclude_terms": [],
                "negative_constraints": [],
                "answer_priority_score": _infer_priority(doc.get("risk_level", "")),
                "applicable_population": ["通用"],
                "requires_medical_escalation": "critical" in doc.get("risk_level", ""),
                "scenario": [],
                "risk_tags": [],
                "red_flags": [],
                "source_doc_ids": [source] if source else [],
                "text": f"{title}\n\n{rules_text}",
            }
            chunks.append(chunk)

    # 从"红旗信号"部分提取 red_flag_signal
    flags_text = doc["sections"].get("红旗信号", "")
    if flags_text:
        flag_lines = [line.strip() for line in flags_text.split("\n")
                      if line.strip() and line.strip().startswith("- ")]

        for i, fl in enumerate(flag_lines, 1):
            fl_clean = fl.lstrip("- ").strip()
            parts = re.split(r"→|->", fl_clean)
            term = parts[0].strip() if parts else fl_clean
            attrs = parts[1].strip() if len(parts) > 1 else ""

            severity = "critical" if "critical" in attrs else "high"
            stop = "stop_activity=true" in attrs or "critical" in attrs

            chunk = {
                "chunk_id": f"supp_{file_stem}_rf_{i:03d}",
                "chunk_type": "red_flag_signal",
                "title": f"{term} 红旗信号（{title}）",
                "module": module,
                "canonical_term": term,
                "synonyms": [],
                "severity": severity,
                "stop_activity": stop,
                "requires_medical_escalation": "medical" in attrs or severity == "critical",
                "preferred_routes": ["urgent_medical"] if severity == "critical" else ["environmental_survival"],
                "related_modules": [module],
                "trigger_terms": [term],
                "exclude_terms": [],
                "negative_constraints": [],
                "answer_priority_score": 100 if severity == "critical" else 90,
                "applicable_population": ["通用"],
                "scenario": [],
                "risk_tags": [term],
                "red_flags": [],
                "source_doc_ids": [source] if source else [],
                "text": fl_clean,
            }
            chunks.append(chunk)

    # 从"核心内容"部分提取 source_explanation
    core_text = doc["sections"].get("核心内容", "")
    if core_text:
        chunk = {
            "chunk_id": f"supp_{file_stem}_expl",
            "chunk_type": "source_explanation",
            "title": f"{title} — 背景知识",
            "module": module,
            "summary": core_text[:300],
            "use_case": doc["sections"].get("使用场景", ""),
            "trigger_terms": _extract_trigger_terms(title, core_text),
            "exclude_terms": [],
            "negative_constraints": [],
            "answer_priority_score": 45,
            "applicable_population": ["通用"],
            "requires_medical_escalation": False,
            "scenario": [],
            "risk_tags": [],
            "red_flags": [],
            "source_doc_ids": [source] if source else [],
            "text": core_text,
        }
        chunks.append(chunk)

    return chunks


def _extract_trigger_terms(title: str, text: str) -> List[str]:
    """从标题和文本中提取 trigger terms。"""
    terms = []
    title_words = re.findall(r"[\u4e00-\u9fff]+", title)
    terms.extend([w for w in title_words if len(w) >= 2])

    en_terms = re.findall(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\b", title)
    terms.extend(en_terms[:3])

    return list(set(terms))[:10]


def _infer_priority(risk_level: str) -> int:
    if "critical" in risk_level:
        return 95
    if "high" in risk_level:
        return 85
    if "moderate" in risk_level:
        return 70
    return 55


def main():
    parser = argparse.ArgumentParser(description="专业资料补充入库")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    print("=" * 60)
    print("Professional Supplements → V2 Chunks")
    print("=" * 60)

    if not SUPPLEMENTS_DIR.exists():
        print(f"资料目录不存在: {SUPPLEMENTS_DIR}")
        return

    all_chunks: List[Dict] = []
    doc_count = 0

    for md_file in sorted(SUPPLEMENTS_DIR.rglob("*.md")):
        if md_file.name == "README.md":
            continue

        doc = parse_supplement_doc(md_file)
        chunks = doc_to_chunks(doc)
        all_chunks.extend(chunks)
        doc_count += 1

        rel_path = md_file.relative_to(SUPPLEMENTS_DIR)
        print(f"  {rel_path}: {len(chunks)} chunks")

    print(f"\n共处理 {doc_count} 份资料，生成 {len(all_chunks)} 个 V2 chunks")

    # 按 chunk_type 统计
    by_type: Dict[str, int] = {}
    for c in all_chunks:
        ct = c.get("chunk_type", "unknown")
        by_type[ct] = by_type.get(ct, 0) + 1
    for ct, count in sorted(by_type.items()):
        print(f"    {ct}: {count}")

    if args.dry_run:
        print("\n[DRY RUN] 未写入文件")
        return

    # 写入补充 chunks 文件
    V2_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = V2_OUTPUT_DIR / "supplementary_chunks.jsonl"
    with open(out_path, "w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"\n→ 写入 {out_path} ({len(all_chunks)} chunks)")
    print("=" * 60)


if __name__ == "__main__":
    main()
