"""
GOA 知识库拆分上传脚本
将 rules_v5.jsonl / decision_trees_v5.json / red_flags_v5.jsonl
按每条规则/每棵树/每条红旗拆成独立文档，上传至 Ragflow dataset。
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import List, Dict, Any

import requests

RAGFLOW_BASE_URL = os.getenv("RAGFLOW_BASE_URL", "http://117.50.145.8:32657")
RAGFLOW_TOKEN = os.getenv("RAGFLOW_TOKEN", "ragflow-oN329t21OuKmQ7CCJM_irL6xd51SzCuksHcnZ835tEU")
DATASET_ID = "49e246ae1c5f11f1919a7af60be9bfc2"

GOA_DIR = Path(__file__).resolve().parent.parent / "_local_uploads" / "goa"
RULES_PATH = GOA_DIR / "20_rule_kb" / "rules_v5.jsonl"
TREES_PATH = GOA_DIR / "20_rule_kb" / "decision_trees_v5.json"
FLAGS_PATH = GOA_DIR / "21_redflag_kb" / "red_flags_v5.jsonl"

sess = requests.Session()


def headers() -> dict:
    return {
        "Authorization": f"Bearer {RAGFLOW_TOKEN}",
    }


def list_documents(dataset_id: str) -> List[Dict[str, Any]]:
    docs = []
    page = 1
    while True:
        resp = sess.get(
            f"{RAGFLOW_BASE_URL}/api/v1/datasets/{dataset_id}/documents",
            headers=headers(),
            params={"page": page, "page_size": 100},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json().get("data", {})
        items = data.get("docs", []) if isinstance(data, dict) else []
        if not items:
            break
        docs.extend(items)
        page += 1
        if len(items) < 100:
            break
    return docs


def delete_documents(dataset_id: str, doc_ids: List[str]) -> None:
    if not doc_ids:
        return
    resp = sess.delete(
        f"{RAGFLOW_BASE_URL}/api/v1/datasets/{dataset_id}/documents",
        headers={**headers(), "Content-Type": "application/json"},
        json={"ids": doc_ids},
        timeout=30,
    )
    resp.raise_for_status()
    print(f"  deleted {len(doc_ids)} documents")


def upload_file(dataset_id: str, file_path: str, file_name: str) -> str:
    h = headers()
    with open(file_path, "rb") as f:
        resp = sess.post(
            f"{RAGFLOW_BASE_URL}/api/v1/datasets/{dataset_id}/documents",
            headers=h,
            files={"file": (file_name, f, "application/octet-stream")},
            timeout=120,
        )
    resp.raise_for_status()
    body = resp.json()
    docs = body.get("data", [])
    if isinstance(docs, list) and docs:
        return docs[0].get("id", "")
    return ""


def trigger_parse(dataset_id: str, doc_ids: List[str]) -> None:
    if not doc_ids:
        return
    resp = sess.post(
        f"{RAGFLOW_BASE_URL}/api/v1/datasets/{dataset_id}/chunks",
        headers={**headers(), "Content-Type": "application/json"},
        json={"document_ids": doc_ids},
        timeout=60,
    )
    resp.raise_for_status()


def wait_parse_done(dataset_id: str, doc_ids: List[str], timeout: int = 600):
    """轮询文档状态直到全部解析完成"""
    start = time.time()
    remaining = set(doc_ids)
    while remaining and (time.time() - start) < timeout:
        time.sleep(5)
        docs = list_documents(dataset_id)
        doc_map = {d["id"]: d for d in docs if "id" in d}
        done = set()
        for did in remaining:
            d = doc_map.get(did, {})
            status = d.get("run", "") or d.get("status", "")
            if status in ("1", "done", "SUCCEEDED", "2"):
                done.add(did)
            elif status in ("FAILED", "3"):
                print(f"  WARNING: doc {did} ({d.get('name','?')}) parse FAILED")
                done.add(did)
        remaining -= done
        elapsed = int(time.time() - start)
        print(f"  [{elapsed}s] parsed: {len(doc_ids) - len(remaining)}/{len(doc_ids)}", end="\r")
    print()
    if remaining:
        print(f"  WARNING: {len(remaining)} docs still not parsed after {timeout}s")


def safe_name(s: str) -> str:
    """移除文件名中不安全的字符"""
    return s.replace("/", "_").replace("\\", "_").replace(" ", "_").replace(":", "_")


def split_rules(jsonl_path: Path, tmpdir: str) -> List[str]:
    """拆 rules_v5.jsonl → 每条 rule 一个 .txt"""
    files = []
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rule = json.loads(line)
            rule_id = rule.get("rule_id", "UNKNOWN")
            module = safe_name(rule.get("module", "misc"))
            name = rule.get("rule_name", "")
            readable = format_rule_readable(rule)
            fname = f"rule_{rule_id}_{module}.txt"
            fpath = os.path.join(tmpdir, fname)
            with open(fpath, "w", encoding="utf-8") as out:
                out.write(readable)
            files.append((fpath, fname))
    return files


def format_rule_readable(rule: dict) -> str:
    """把 rule JSON 转为更可读的文本格式，利于向量和关键词匹配"""
    lines = []
    lines.append(f"规则ID: {rule.get('rule_id', '')}")
    lines.append(f"模块: {rule.get('module', '')}")
    lines.append(f"规则名称: {rule.get('rule_name', '')}")
    lines.append(f"条件: {rule.get('condition', '')}")
    lines.append(f"行动建议: {rule.get('action', '')}")

    triggers = rule.get("trigger_terms", {})
    if triggers:
        terms = [str(v) for v in (triggers.values() if isinstance(triggers, dict) else triggers)]
        lines.append(f"触发词: {', '.join(terms)}")

    excludes = rule.get("exclude_terms", {})
    if excludes:
        terms = [str(v) for v in (excludes.values() if isinstance(excludes, dict) else excludes)]
        lines.append(f"排除词: {', '.join(terms)}")

    neg = rule.get("negative_constraints", {})
    if neg:
        constraints = [str(v) for v in (neg.values() if isinstance(neg, dict) else neg)]
        lines.append(f"禁止输出: {'; '.join(constraints)}")

    lines.append(f"优先级分数: {rule.get('answer_priority_score', '')}")

    pop = rule.get("applicable_population", {})
    if pop:
        pops = [str(v) for v in (pop.values() if isinstance(pop, dict) else pop)]
        lines.append(f"适用人群: {', '.join(pops)}")

    lines.append(f"需要医疗升级: {'是' if rule.get('requires_medical_escalation') else '否'}")

    scenarios = rule.get("scenario", {})
    if scenarios:
        scns = [str(v) for v in (scenarios.values() if isinstance(scenarios, dict) else scenarios)]
        lines.append(f"场景: {', '.join(scns)}")

    risks = rule.get("risk_tags", {})
    if risks:
        tags = [str(v) for v in (risks.values() if isinstance(risks, dict) else risks)]
        lines.append(f"风险标签: {', '.join(tags)}")

    red = rule.get("red_flags", {})
    if red:
        flags = [str(v) for v in (red.values() if isinstance(red, dict) else red)]
        lines.append(f"红旗信号: {', '.join(flags)}")

    return "\n".join(lines)


def split_trees(json_path: Path, tmpdir: str) -> List[str]:
    """拆 decision_trees_v5.json → 每棵树一个 .txt"""
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    files = []
    for tree_key, tree_data in data.items():
        readable = format_tree_readable(tree_key, tree_data)
        fname = f"tree_{tree_key}.txt"
        fpath = os.path.join(tmpdir, fname)
        with open(fpath, "w", encoding="utf-8") as out:
            out.write(readable)
        files.append((fpath, fname))
    return files


def format_tree_readable(key: str, tree: dict) -> str:
    """决策树转可读文本"""
    lines = []
    lines.append(f"决策树: {key}")
    lines.append(f"入口问题: {tree.get('entry', '')}")
    lines.append("")

    nodes = tree.get("nodes", {})
    if isinstance(nodes, dict):
        node_iter = sorted(nodes.items(), key=lambda x: str(x[0]))
    elif isinstance(nodes, list):
        node_iter = [(str(i), n) for i, n in enumerate(nodes) if isinstance(n, dict)]
    else:
        node_iter = []
    for _, node in node_iter:
        nid = node.get("id", "?")
        q = node.get("question", "")
        yes = node.get("yes", "")
        no = node.get("no", "")
        lines.append(f"  节点 {nid}: {q}")
        lines.append(f"    → 是: {yes}")
        lines.append(f"    → 否: {no}")

    outcomes = tree.get("outcomes", {})
    if isinstance(outcomes, dict):
        lines.append("")
        lines.append("结果节点:")
        for oid, outcome in outcomes.items():
            if isinstance(outcome, dict):
                action = outcome.get("action", "")
                risk = outcome.get("risk_level", "")
                lines.append(f"  {oid}: {action} (风险级别: {risk})")
            else:
                lines.append(f"  {oid}: {outcome}")
    elif isinstance(outcomes, list):
        lines.append("")
        lines.append("结果节点:")
        for outcome in outcomes:
            if isinstance(outcome, dict):
                oid = outcome.get("id", "?")
                action = outcome.get("action", "")
                risk = outcome.get("risk_level", "")
                lines.append(f"  {oid}: {action} (风险级别: {risk})")
            else:
                lines.append(f"  {outcome}")

    return "\n".join(lines)


def split_flags(jsonl_path: Path, tmpdir: str) -> List[str]:
    """拆 red_flags_v5.jsonl → 每条红旗一个 .txt"""
    files = []
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            flag = json.loads(line)
            flag_id = flag.get("red_flag_id", "UNKNOWN")
            module = safe_name(flag.get("module", "misc"))
            readable = format_flag_readable(flag)
            fname = f"flag_{flag_id}_{module}.txt"
            fpath = os.path.join(tmpdir, fname)
            with open(fpath, "w", encoding="utf-8") as out:
                out.write(readable)
            files.append((fpath, fname))
    return files


def format_flag_readable(flag: dict) -> str:
    """红旗信号转可读文本"""
    lines = []
    lines.append(f"红旗信号ID: {flag.get('red_flag_id', '')}")
    lines.append(f"触发词: {flag.get('term', '')}")
    lines.append(f"来源文档: {flag.get('source_doc_id', '')}")
    lines.append(f"模块: {flag.get('module', '')}")
    lines.append(f"严重程度: {flag.get('severity', '')}")
    lines.append(f"停止活动: {'是' if flag.get('stop_activity') else '否'}")
    lines.append(f"行动: {flag.get('action', '')}")

    overrides = flag.get("overrides_training_advice", None)
    if overrides is not None:
        lines.append(f"覆盖训练建议: {'是' if overrides else '否'}")

    esc = flag.get("escalation", "")
    if esc:
        lines.append(f"升级处理: {esc}")

    variants = flag.get("variants", {})
    if variants:
        vs = [str(v) for v in (variants.values() if isinstance(variants, dict) else variants)]
        lines.append(f"变体表述: {', '.join(vs)}")

    companion = flag.get("companion_flags", {})
    if companion:
        cs = [str(v) for v in (companion.values() if isinstance(companion, dict) else companion)]
        lines.append(f"关联红旗: {', '.join(cs)}")

    return "\n".join(lines)


def batch_upload(dataset_id: str, file_list: list, label: str) -> List[str]:
    """批量上传文件，返回 doc_ids"""
    doc_ids = []
    total = len(file_list)
    for i, (fpath, fname) in enumerate(file_list):
        try:
            doc_id = upload_file(dataset_id, fpath, fname)
            if doc_id:
                doc_ids.append(doc_id)
            print(f"  [{label}] {i+1}/{total} uploaded: {fname}", end="\r")
        except Exception as e:
            print(f"\n  ERROR uploading {fname}: {e}")
    print(f"\n  [{label}] {len(doc_ids)}/{total} uploaded successfully")
    return doc_ids


def main():
    print("=" * 60)
    print("GOA 知识库拆分上传脚本")
    print("=" * 60)
    print(f"Ragflow: {RAGFLOW_BASE_URL}")
    print(f"Dataset: {DATASET_ID}")
    print()

    # 确认源文件存在
    for p, name in [(RULES_PATH, "rules_v5.jsonl"), (TREES_PATH, "decision_trees_v5.json"), (FLAGS_PATH, "red_flags_v5.jsonl")]:
        if not p.exists():
            print(f"ERROR: {name} not found at {p}")
            sys.exit(1)

    # Step 1: 列出现有文档，删除旧的合并文件
    print("[1/6] 列出现有文档...")
    existing = list_documents(DATASET_ID)
    print(f"  现有文档: {len(existing)}")

    old_names = {"rules_v5.jsonl", "decision_trees_v5.json", "red_flags_v5.jsonl"}
    old_ids = [d["id"] for d in existing if d.get("name", "") in old_names]
    if old_ids:
        print(f"[1.5] 删除旧合并文件: {[d.get('name') for d in existing if d['id'] in old_ids]}")
        delete_documents(DATASET_ID, old_ids)
    else:
        print("  未找到旧合并文件，跳过删除")

    with tempfile.TemporaryDirectory(prefix="goa_split_") as tmpdir:
        # Step 2: 拆分 rules
        print("\n[2/6] 拆分 rules_v5.jsonl...")
        rule_files = split_rules(RULES_PATH, tmpdir)
        print(f"  拆分为 {len(rule_files)} 个独立规则文件")

        # Step 3: 拆分 decision_trees
        print("\n[3/6] 拆分 decision_trees_v5.json...")
        tree_files = split_trees(TREES_PATH, tmpdir)
        print(f"  拆分为 {len(tree_files)} 棵独立决策树文件")

        # Step 4: 拆分 red_flags
        print("\n[4/6] 拆分 red_flags_v5.jsonl...")
        flag_files = split_flags(FLAGS_PATH, tmpdir)
        print(f"  拆分为 {len(flag_files)} 个独立红旗文件")

        # Step 5: 批量上传
        print("\n[5/6] 上传到 Ragflow...")
        all_doc_ids = []

        rule_ids = batch_upload(DATASET_ID, rule_files, "rules")
        all_doc_ids.extend(rule_ids)

        tree_ids = batch_upload(DATASET_ID, tree_files, "trees")
        all_doc_ids.extend(tree_ids)

        flag_ids = batch_upload(DATASET_ID, flag_files, "flags")
        all_doc_ids.extend(flag_ids)

        print(f"\n  共上传 {len(all_doc_ids)} 个文档")

        # Step 6: 触发解析
        if all_doc_ids:
            print("\n[6/6] 触发解析...")
            batch_size = 50
            for i in range(0, len(all_doc_ids), batch_size):
                batch = all_doc_ids[i:i + batch_size]
                trigger_parse(DATASET_ID, batch)
                print(f"  triggered parse for docs {i+1}-{i+len(batch)}")

            print("\n等待解析完成（预计 2-5 分钟）...")
            wait_parse_done(DATASET_ID, all_doc_ids, timeout=600)

    print("\n" + "=" * 60)
    print("完成！")
    print(f"  Rules:  {len(rule_files)} 条")
    print(f"  Trees:  {len(tree_files)} 棵")
    print(f"  Flags:  {len(flag_files)} 条")
    print(f"  总计:   {len(rule_files) + len(tree_files) + len(flag_files)} 个独立文档")
    print("=" * 60)


if __name__ == "__main__":
    main()
