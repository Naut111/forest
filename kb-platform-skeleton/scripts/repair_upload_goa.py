"""
补传失败的 GOA 文档（带重试逻辑）+ 等待解析完成
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

import requests

RAGFLOW_BASE_URL = os.getenv("RAGFLOW_BASE_URL", "http://117.50.145.8:32657")
RAGFLOW_TOKEN = os.getenv("RAGFLOW_TOKEN", "ragflow-oN329t21OuKmQ7CCJM_irL6xd51SzCuksHcnZ835tEU")
DATASET_ID = "49e246ae1c5f11f1919a7af60be9bfc2"

GOA_DIR = Path(__file__).resolve().parent.parent / "_local_uploads" / "goa"
RULES_PATH = GOA_DIR / "20_rule_kb" / "rules_v5.jsonl"
TREES_PATH = GOA_DIR / "20_rule_kb" / "decision_trees_v5.json"
FLAGS_PATH = GOA_DIR / "21_redflag_kb" / "red_flags_v5.jsonl"

sess = requests.Session()

# import the formatting functions from the main script
sys.path.insert(0, str(Path(__file__).resolve().parent))
from split_and_upload_goa import (
    format_rule_readable, format_tree_readable, format_flag_readable, safe_name,
    headers, list_documents, upload_file, trigger_parse
)


def upload_with_retry(dataset_id, fpath, fname, retries=5, delay=10):
    for attempt in range(retries):
        try:
            doc_id = upload_file(dataset_id, fpath, fname)
            return doc_id
        except Exception as e:
            if "503" in str(e) and attempt < retries - 1:
                print(f"    503 on {fname}, retry {attempt+1}/{retries} in {delay}s...")
                time.sleep(delay)
                delay *= 1.5
            else:
                raise


def get_existing_names(dataset_id):
    docs = list_documents(dataset_id)
    return {d.get("name", "") for d in docs}


def main():
    print("=" * 60)
    print("GOA 补传脚本")
    print("=" * 60)

    existing_names = get_existing_names(DATASET_ID)
    print(f"现有文档: {len(existing_names)}")

    new_doc_ids = []

    with tempfile.TemporaryDirectory(prefix="goa_repair_") as tmpdir:
        # --- Rules ---
        missing_rules = []
        with open(RULES_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rule = json.loads(line)
                rule_id = rule.get("rule_id", "UNKNOWN")
                module = safe_name(rule.get("module", "misc"))
                fname = f"rule_{rule_id}_{module}.txt"
                if fname not in existing_names:
                    readable = format_rule_readable(rule)
                    fpath = os.path.join(tmpdir, fname)
                    with open(fpath, "w", encoding="utf-8") as out:
                        out.write(readable)
                    missing_rules.append((fpath, fname))

        print(f"\n缺失 rules: {len(missing_rules)}")
        for fpath, fname in missing_rules:
            try:
                doc_id = upload_with_retry(DATASET_ID, fpath, fname)
                if doc_id:
                    new_doc_ids.append(doc_id)
                print(f"  uploaded: {fname}")
            except Exception as e:
                print(f"  FAILED: {fname}: {e}")

        # --- Trees ---
        missing_trees = []
        with open(TREES_PATH, encoding="utf-8") as f:
            data = json.load(f)
        for tree_key, tree_data in data.items():
            fname = f"tree_{tree_key}.txt"
            if fname not in existing_names:
                readable = format_tree_readable(tree_key, tree_data)
                fpath = os.path.join(tmpdir, fname)
                with open(fpath, "w", encoding="utf-8") as out:
                    out.write(readable)
                missing_trees.append((fpath, fname))

        print(f"\n缺失 trees: {len(missing_trees)}")
        for fpath, fname in missing_trees:
            try:
                doc_id = upload_with_retry(DATASET_ID, fpath, fname)
                if doc_id:
                    new_doc_ids.append(doc_id)
                print(f"  uploaded: {fname}")
            except Exception as e:
                print(f"  FAILED: {fname}: {e}")

        # --- Flags ---
        missing_flags = []
        with open(FLAGS_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                flag = json.loads(line)
                flag_id = flag.get("red_flag_id", "UNKNOWN")
                module = safe_name(flag.get("module", "misc"))
                fname = f"flag_{flag_id}_{module}.txt"
                if fname not in existing_names:
                    readable = format_flag_readable(flag)
                    fpath = os.path.join(tmpdir, fname)
                    with open(fpath, "w", encoding="utf-8") as out:
                        out.write(readable)
                    missing_flags.append((fpath, fname))

        print(f"\n缺失 flags: {len(missing_flags)}")
        for fpath, fname in missing_flags:
            try:
                doc_id = upload_with_retry(DATASET_ID, fpath, fname)
                if doc_id:
                    new_doc_ids.append(doc_id)
                print(f"  uploaded: {fname}")
            except Exception as e:
                print(f"  FAILED: {fname}: {e}")

    # Trigger parse for newly uploaded
    if new_doc_ids:
        print(f"\n触发解析 {len(new_doc_ids)} 个新文档...")
        batch_size = 50
        for i in range(0, len(new_doc_ids), batch_size):
            batch = new_doc_ids[i:i + batch_size]
            try:
                trigger_parse(DATASET_ID, batch)
                print(f"  triggered: {i+1}-{i+len(batch)}")
            except Exception as e:
                print(f"  trigger failed: {e}")

    # Check overall parsing status
    print("\n检查整体解析状态...")
    time.sleep(10)
    try:
        docs = list_documents(DATASET_ID)
        total = len(docs)
        parsed = sum(1 for d in docs if d.get("run", "") in ("1", "done", "SUCCEEDED", "2"))
        failed = sum(1 for d in docs if d.get("run", "") in ("FAILED", "3"))
        pending = total - parsed - failed
        print(f"  总计: {total}  已解析: {parsed}  失败: {failed}  等待中: {pending}")
    except Exception as e:
        print(f"  查询失败: {e}")

    print("\n完成！")


if __name__ == "__main__":
    main()
