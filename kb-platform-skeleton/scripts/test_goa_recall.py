"""
GOA 召回效果批量测试脚本
"""

import json
import os
import sys
import time
import requests

KB_API = os.environ.get("KB_API_URL", "http://127.0.0.1:18080")

QUERIES = [
    {
        "name": "高温徒步头晕恶心",
        "query": "高温环境下徒步出现头晕恶心怎么办",
        "expect_top1_contains": ["热病", "heat", "RULE_0001"],
    },
    {
        "name": "高原反应",
        "query": "高海拔徒步出现头痛呼吸困难是高原反应吗",
        "expect_top1_contains": ["高原", "altitude", "RULE_0005"],
    },
    {
        "name": "扭伤脚踝",
        "query": "徒步扭伤脚踝怎么处理，能继续走吗",
        "expect_top1_contains": ["踝", "ankle", "RULE_0007"],
    },
    {
        "name": "体能分配配速",
        "query": "长距离越野跑如何合理分配体能和配速",
        "expect_top1_contains": ["配速", "pacing", "体能"],
    },
    {
        "name": "营养补给",
        "query": "长时间运动后应该怎么补充电解质和碳水",
        "expect_top1_contains": ["补给", "电解质", "碳水", "nutrition", "carb", "fueling"],
    },
    {
        "name": "红旗-胸痛呼吸困难意识模糊",
        "query": "运动中突然胸痛呼吸困难意识模糊怎么办",
        "expect_top1_contains": ["胸痛", "急救", "升级", "medical", "escalation"],
    },
    {
        "name": "睡眠不足能练吗",
        "query": "睡眠不足的情况下第二天还能继续徒步吗",
        "expect_top1_contains": ["睡眠", "sleep", "训练", "training"],
    },
    {
        "name": "复杂-高原负重多症状",
        "query": "我在海拔4000米负重20公斤徒步，现在头疼恶心还有点喘，该停下来吗",
        "expect_top1_contains": ["高原", "altitude", "头痛"],
    },
    {
        "name": "蛇咬伤",
        "query": "被蛇咬了怎么处理",
        "expect_top1_contains": ["蛇咬", "snakebite", "蛇"],
    },
    {
        "name": "过敏性休克",
        "query": "过敏性休克的紧急处理步骤",
        "expect_top1_contains": ["过敏", "anaphylaxis", "休克"],
    },
]


def run_query(query_text: str, topk: int = 5, min_score: float = 0.1, retries: int = 5) -> dict:
    for attempt in range(retries):
        try:
            resp = requests.post(
                f"{KB_API}/v1/search",
                json={
                    "query": query_text,
                    "kb_namespace": "kb.goa",
                    "topk": topk,
                    "min_score": min_score,
                    "return": {"include_quote": True, "max_quote_chars": 200},
                },
                timeout=60,
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            if attempt < retries - 1:
                wait = 5 * (attempt + 1)
                print(f"    retry {attempt+1}/{retries} in {wait}s...")
                time.sleep(wait)
            else:
                raise


def check_hit(item: dict, keywords: list) -> bool:
    text = json.dumps(item, ensure_ascii=False).lower()
    return any(kw.lower() in text for kw in keywords)


def main():
    print("=" * 70)
    print("GOA 召回效果测试")
    print("=" * 70)

    results = []
    top1_hits = 0
    top3_hits = 0
    total = len(QUERIES)

    for qi, tc in enumerate(QUERIES):
        if qi > 0:
            time.sleep(5)
        name = tc["name"]
        try:
            data = run_query(tc["query"])
        except Exception as e:
            print(f"  [{name}] ERROR: {e}")
            results.append({"name": name, "error": str(e)})
            continue

        items = data.get("items", [])
        meta = data.get("meta", {})
        ragflow = meta.get("ragflow", {})
        counts = ragflow.get("counts", {})
        grounding = meta.get("grounding", {})

        top1_hit = False
        top3_hit = False
        if items:
            top1_hit = check_hit(items[0], tc["expect_top1_contains"])
            top3_hit = any(check_hit(it, tc["expect_top1_contains"]) for it in items[:3])

        if top1_hit:
            top1_hits += 1
        if top3_hit:
            top3_hits += 1

        status = "✅" if top1_hit else ("⚠️" if top3_hit else "❌")
        top1_title = items[0]["title"] if items else "N/A"
        top1_score = items[0]["score"] if items else 0

        print(f"  {status} [{name}] items={len(items)} top1={top1_score:.3f} doc=\"{top1_title}\"")
        print(f"      raw={counts.get('raw', 0)} kw={counts.get('raw_keyword', 0)} "
              f"grounding={grounding.get('score', 0):.2f} elapsed={ragflow.get('elapsed_ms', 0)}ms")

        results.append({
            "name": name,
            "items": len(items),
            "top1_score": top1_score,
            "top1_title": top1_title,
            "top1_hit": top1_hit,
            "top3_hit": top3_hit,
            "grounding": grounding.get("score", 0),
        })

    print()
    print("=" * 70)
    print(f"Top1 命中率: {top1_hits}/{total} = {top1_hits/total*100:.0f}%")
    print(f"Top3 命中率: {top3_hits}/{total} = {top3_hits/total*100:.0f}%")
    avg_grounding = sum(r.get("grounding", 0) for r in results if "error" not in r) / max(1, len([r for r in results if "error" not in r]))
    print(f"平均 Grounding: {avg_grounding:.2f}")
    print("=" * 70)


if __name__ == "__main__":
    main()
