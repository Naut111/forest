from __future__ import annotations

"""KB 平台级检索评测（离线回归）。

支持两类评测模式：
1. kb.search 检索质量评测（默认）
2. /invoke 端到端业务评测（--mode invoke）

检索质量指标：Recall@K / MRR@K / NDCG@K / Top1DocHit / DocDiversity@K
                DuplicateDocRate@K / AdjacentChunkRate@K / CrossDocCitationRate
业务质量指标：status=ok 成功率 / citations>=N 比例 / domain_result 完整率
                跨文档串引比例 / 响应延迟 P50/P95
"""

import argparse
import json
import math
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import requests


# ---- 数据结构 ----

@dataclass(frozen=True)
class RelevantKey:
    dataset_id: str
    doc_id: str
    chunk_id: Optional[str] = None


@dataclass
class EvalReport:
    """单次评测的汇总报告。"""
    mode: str = "search"
    total_cases: int = 0
    executed_cases: int = 0
    skipped_cases: int = 0
    error_cases: int = 0
    k_metrics: Dict[int, Dict[str, float]] = field(default_factory=dict)
    top1_doc_hit: float = 0.0
    adjacent_chunk_rate: float = 0.0
    cross_doc_citation_rate: float = 0.0
    # /invoke 业务指标
    invoke_ok_rate: float = 0.0
    citations_gte2_rate: float = 0.0
    citations_gte3_rate: float = 0.0
    domain_result_complete_rate: float = 0.0
    latency_p50_ms: float = 0.0
    latency_p95_ms: float = 0.0
    per_case: List[Dict[str, Any]] = field(default_factory=list)
    thresholds: Dict[str, Any] = field(default_factory=dict)
    passed: bool = True
    failures: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "total_cases": self.total_cases,
            "executed_cases": self.executed_cases,
            "skipped_cases": self.skipped_cases,
            "error_cases": self.error_cases,
            "top1_doc_hit": round(self.top1_doc_hit, 4),
            "adjacent_chunk_rate": round(self.adjacent_chunk_rate, 4),
            "cross_doc_citation_rate": round(self.cross_doc_citation_rate, 4),
            "invoke_ok_rate": round(self.invoke_ok_rate, 4),
            "citations_gte2_rate": round(self.citations_gte2_rate, 4),
            "citations_gte3_rate": round(self.citations_gte3_rate, 4),
            "domain_result_complete_rate": round(self.domain_result_complete_rate, 4),
            "latency_p50_ms": round(self.latency_p50_ms, 1),
            "latency_p95_ms": round(self.latency_p95_ms, 1),
            "k_metrics": {
                k: {name: round(v, 4) for name, v in metrics.items()}
                for k, metrics in self.k_metrics.items()
            },
            "thresholds": self.thresholds,
            "passed": self.passed,
            "failures": self.failures,
        }


# ---- JSONL 解析 ----

def _iter_jsonl(path: str) -> Iterable[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            yield json.loads(line)


def _parse_k_list(text: str) -> List[int]:
    out: List[int] = []
    for part in (text or "").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            out.append(int(part))
        except ValueError:
            pass
    out = sorted(set([k for k in out if k > 0]))
    return out or [1, 3, 5]


def _relevant_keys(case: Dict[str, Any]) -> List[RelevantKey]:
    rel = case.get("relevant") or []
    out: List[RelevantKey] = []
    if not isinstance(rel, list):
        return out
    for item in rel:
        if not isinstance(item, dict):
            continue
        dataset_id = str(item.get("dataset_id") or "").strip()
        doc_id = str(item.get("doc_id") or "").strip()
        chunk_id = str(item.get("chunk_id") or "").strip() or None
        if dataset_id and doc_id:
            out.append(RelevantKey(dataset_id=dataset_id, doc_id=doc_id, chunk_id=chunk_id))
    return out


# ---- 检索质量指标 ----

def _match(item: Dict[str, Any], rel: RelevantKey) -> bool:
    if str(item.get("dataset_id") or "") != rel.dataset_id:
        return False
    if str(item.get("doc_id") or "") != rel.doc_id:
        return False
    if rel.chunk_id is None:
        return True
    return str(item.get("chunk_id") or "") == rel.chunk_id


def _first_hit_rank(items: Sequence[Dict[str, Any]], relevant: Sequence[RelevantKey], k: int) -> Optional[int]:
    top = items[:k]
    for idx, it in enumerate(top, start=1):
        for rel in relevant:
            if _match(it, rel):
                return idx
    return None


def _dcg(rank: int) -> float:
    return 1.0 / math.log2(rank + 1.0)


def _ndcg(items: Sequence[Dict[str, Any]], relevant: Sequence[RelevantKey], k: int) -> float:
    hit_rank = _first_hit_rank(items, relevant, k)
    if hit_rank is None:
        return 0.0
    dcg_val = _dcg(hit_rank)
    idcg = _dcg(1)
    return float(dcg_val / idcg) if idcg > 0 else 0.0


def _recall(items: Sequence[Dict[str, Any]], relevant: Sequence[RelevantKey], k: int) -> float:
    return 1.0 if _first_hit_rank(items, relevant, k) is not None else 0.0


def _mrr(items: Sequence[Dict[str, Any]], relevant: Sequence[RelevantKey], k: int) -> float:
    rank = _first_hit_rank(items, relevant, k)
    return (1.0 / float(rank)) if rank else 0.0


def _top1_doc_hit(items: Sequence[Dict[str, Any]], relevant: Sequence[RelevantKey]) -> float:
    if not items:
        return 0.0
    top = items[0]
    return 1.0 if any(_match(top, rel) for rel in relevant) else 0.0


def _doc_diversity(items: Sequence[Dict[str, Any]], k: int) -> float:
    top = items[:k]
    if not top:
        return 0.0
    unique = {f"{str(it.get('dataset_id') or '')}:{str(it.get('doc_id') or '')}" for it in top}
    return float(len(unique) / len(top))


def _duplicate_doc_rate(items: Sequence[Dict[str, Any]], k: int) -> float:
    top = items[:k]
    if len(top) <= 1:
        return 0.0
    doc_keys = [f"{str(it.get('dataset_id') or '')}:{str(it.get('doc_id') or '')}" for it in top]
    unique = len(set(doc_keys))
    return float((len(doc_keys) - unique) / len(doc_keys))


def _adjacent_chunk_rate(items: Sequence[Dict[str, Any]], k: int) -> float:
    """TopK 中属于同文档且 chunk_order 相邻的 chunk 对占比。"""
    top = items[:k]
    if len(top) <= 1:
        return 0.0
    by_doc: Dict[str, List[Optional[int]]] = {}
    for it in top:
        doc_key = f"{str(it.get('dataset_id') or '')}:{str(it.get('doc_id') or '')}"
        payload = it.get("payload") or {}
        identity = payload.get("_kb_identity") or {}
        order = identity.get("chunk_order")
        if order is not None:
            try:
                order = int(order)
            except (TypeError, ValueError):
                order = None
        by_doc.setdefault(doc_key, []).append(order)
    adjacent_pairs = 0
    total_pairs = 0
    for orders in by_doc.values():
        valid = sorted([o for o in orders if o is not None])
        for i in range(len(valid) - 1):
            total_pairs += 1
            if valid[i + 1] - valid[i] <= 1:
                adjacent_pairs += 1
    return float(adjacent_pairs / max(1, total_pairs)) if total_pairs > 0 else 0.0


def _cross_doc_citation_rate(items: Sequence[Dict[str, Any]], k: int) -> float:
    """TopK 中不同文档来源的占比，越高说明 citations 覆盖面越广。"""
    top = items[:k]
    if not top:
        return 0.0
    doc_keys = {f"{str(it.get('dataset_id') or '')}:{str(it.get('doc_id') or '')}" for it in top}
    return float(len(doc_keys) / len(top))


# ---- HTTP 调用 ----

def _call_search(base_url: str, payload: Dict[str, Any], timeout_sec: float) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    url = base_url.rstrip("/") + "/kb/search"
    resp = requests.post(url, json=payload, timeout=timeout_sec)
    resp.raise_for_status()
    data = resp.json()
    items = data.get("items") or []
    if not isinstance(items, list):
        items = []
    meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    return [it for it in items if isinstance(it, dict)], meta


def _call_invoke(base_url: str, payload: Dict[str, Any], timeout_sec: float) -> Tuple[Dict[str, Any], float]:
    url = base_url.rstrip("/") + "/invoke"
    start = time.perf_counter()
    resp = requests.post(url, json=payload, timeout=timeout_sec)
    elapsed_ms = (time.perf_counter() - start) * 1000
    resp.raise_for_status()
    return resp.json(), elapsed_ms


def _percentile(values: List[float], p: float) -> float:
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    idx = (len(sorted_vals) - 1) * p
    lower = int(idx)
    upper = min(lower + 1, len(sorted_vals) - 1)
    weight = idx - lower
    return sorted_vals[lower] * (1 - weight) + sorted_vals[upper] * weight


# ---- 验收门槛 ----

DEFAULT_THRESHOLDS = {
    "top1_doc_hit_min": 0.85,
    "recall_at_3_min": 0.80,
    "duplicate_doc_rate_at_5_max": 0.30,
    "adjacent_chunk_rate_at_5_max": 0.40,
    "invoke_ok_rate_min": 0.95,
    "citations_gte2_rate_min": 0.70,
    "latency_p95_max_ms": 5000,
}


def _load_thresholds(path: Optional[str]) -> Dict[str, Any]:
    thresholds = dict(DEFAULT_THRESHOLDS)
    if not path:
        return thresholds
    try:
        with open(path, "r", encoding="utf-8") as f:
            custom = json.load(f)
        if isinstance(custom, dict):
            thresholds.update(custom)
    except Exception:
        pass
    return thresholds


def _check_thresholds(report: EvalReport, thresholds: Dict[str, Any]) -> None:
    report.thresholds = thresholds

    def _check(name: str, actual: float, threshold: float, *, higher_is_better: bool = True) -> None:
        if higher_is_better and actual < threshold:
            report.passed = False
            report.failures.append(f"{name}={actual:.4f} < threshold={threshold}")
        elif not higher_is_better and actual > threshold:
            report.passed = False
            report.failures.append(f"{name}={actual:.4f} > threshold={threshold}")

    _check("top1_doc_hit", report.top1_doc_hit, thresholds.get("top1_doc_hit_min", 0))
    if 3 in report.k_metrics:
        _check("recall@3", report.k_metrics[3].get("recall", 0), thresholds.get("recall_at_3_min", 0))
    if 5 in report.k_metrics:
        _check("duplicate_doc_rate@5", report.k_metrics[5].get("duplicate_doc_rate", 0),
               thresholds.get("duplicate_doc_rate_at_5_max", 1.0), higher_is_better=False)
        _check("adjacent_chunk_rate@5", report.k_metrics[5].get("adjacent_chunk_rate", 0),
               thresholds.get("adjacent_chunk_rate_at_5_max", 1.0), higher_is_better=False)
    if report.mode == "invoke":
        _check("invoke_ok_rate", report.invoke_ok_rate, thresholds.get("invoke_ok_rate_min", 0))
        _check("citations_gte2_rate", report.citations_gte2_rate, thresholds.get("citations_gte2_rate_min", 0))
        _check("latency_p95", report.latency_p95_ms, thresholds.get("latency_p95_max_ms", 99999),
               higher_is_better=False)


# ---- 检索评测主流程 ----

def run_search_eval(args: argparse.Namespace) -> EvalReport:
    ks = _parse_k_list(args.k)
    cases = list(_iter_jsonl(args.input))
    report = EvalReport(mode="search", total_cases=len(cases))

    if not cases:
        print("No cases found.", file=sys.stderr)
        return report

    totals: Dict[int, Dict[str, float]] = {
        k: {"recall": 0.0, "mrr": 0.0, "ndcg": 0.0, "doc_diversity": 0.0,
            "duplicate_doc_rate": 0.0, "adjacent_chunk_rate": 0.0, "cross_doc_citation_rate": 0.0}
        for k in ks
    }
    top1_doc_hit_total = 0.0
    n = 0

    for case in cases:
        case_id = str(case.get("id") or "").strip() or f"case_{n+1}"
        query = str(case.get("query") or "").strip()
        dataset_ids = case.get("dataset_ids")
        sources = case.get("sources")
        topk = int(case.get("topk") or max(ks))
        category = str(case.get("category") or "").strip()
        relevant = _relevant_keys(case)

        if not (query and isinstance(dataset_ids, list) and dataset_ids and isinstance(sources, list) and sources):
            print(f"[SKIP] invalid case: {case_id}", file=sys.stderr)
            report.skipped_cases += 1
            continue
        if not relevant:
            print(f"[SKIP] missing relevant labels: {case_id}", file=sys.stderr)
            report.skipped_cases += 1
            continue

        payload = {
            "query": query,
            "dataset_ids": dataset_ids,
            "sources": sources,
            "topk": max(topk, max(ks)),
            "include_quote": True,
        }

        try:
            items, meta = _call_search(args.base_url, payload, args.timeout_sec)
        except Exception as exc:  # noqa: BLE001
            print(f"[ERR] {case_id}: {exc}", file=sys.stderr)
            report.error_cases += 1
            continue

        n += 1
        t1hit = _top1_doc_hit(items, relevant)
        top1_doc_hit_total += t1hit

        case_metrics: Dict[str, Any] = {
            "case_id": case_id,
            "query": query,
            "category": category,
            "top1_doc_hit": t1hit,
            "returned_count": len(items),
        }

        for k in ks:
            r = _recall(items, relevant, k)
            m = _mrr(items, relevant, k)
            nd = _ndcg(items, relevant, k)
            dd = _doc_diversity(items, k)
            dr = _duplicate_doc_rate(items, k)
            acr = _adjacent_chunk_rate(items, k)
            cdr = _cross_doc_citation_rate(items, k)
            totals[k]["recall"] += r
            totals[k]["mrr"] += m
            totals[k]["ndcg"] += nd
            totals[k]["doc_diversity"] += dd
            totals[k]["duplicate_doc_rate"] += dr
            totals[k]["adjacent_chunk_rate"] += acr
            totals[k]["cross_doc_citation_rate"] += cdr
            case_metrics[f"recall@{k}"] = r
            case_metrics[f"mrr@{k}"] = m

        report.per_case.append(case_metrics)

    report.executed_cases = n
    if n > 0:
        report.top1_doc_hit = top1_doc_hit_total / n
        for k in ks:
            report.k_metrics[k] = {name: val / n for name, val in totals[k].items()}
        report.adjacent_chunk_rate = totals.get(max(ks), {}).get("adjacent_chunk_rate", 0) / n
        report.cross_doc_citation_rate = totals.get(max(ks), {}).get("cross_doc_citation_rate", 0) / n

    return report


# ---- /invoke 业务评测主流程 ----

def run_invoke_eval(args: argparse.Namespace) -> EvalReport:
    cases = list(_iter_jsonl(args.input))
    report = EvalReport(mode="invoke", total_cases=len(cases))

    if not cases:
        print("No cases found.", file=sys.stderr)
        return report

    ok_count = 0
    citations_gte2 = 0
    citations_gte3 = 0
    domain_result_complete = 0
    latencies: List[float] = []
    n = 0

    for case in cases:
        case_id = str(case.get("id") or "").strip() or f"case_{n+1}"
        query = str(case.get("query") or "").strip()
        category = str(case.get("category") or "").strip()
        invoke_payload = case.get("invoke_payload") or {}

        if not query:
            print(f"[SKIP] missing query: {case_id}", file=sys.stderr)
            report.skipped_cases += 1
            continue

        payload = {"question": query}
        payload.update(invoke_payload)

        try:
            result, elapsed_ms = _call_invoke(args.base_url, payload, args.timeout_sec)
        except Exception as exc:  # noqa: BLE001
            print(f"[ERR] {case_id}: {exc}", file=sys.stderr)
            report.error_cases += 1
            continue

        n += 1
        latencies.append(elapsed_ms)

        status = str(result.get("status") or "").strip()
        is_ok = status == "ok"
        if is_ok:
            ok_count += 1

        citations = result.get("citations") or []
        if not isinstance(citations, list):
            citations = []
        num_citations = len(citations)
        if num_citations >= 2:
            citations_gte2 += 1
        if num_citations >= 3:
            citations_gte3 += 1

        domain_result = result.get("domain_result")
        dr_complete = (
            isinstance(domain_result, dict)
            and domain_result.get("type")
            and isinstance(domain_result.get("data"), dict)
        )
        if dr_complete:
            domain_result_complete += 1

        # 检查 citations 中跨文档串引（不同 doc_id 的 citation）
        citation_doc_ids = set()
        for c in citations:
            if isinstance(c, dict):
                doc_id = str(c.get("doc_id") or c.get("document_id") or "").strip()
                if doc_id:
                    citation_doc_ids.add(doc_id)

        report.per_case.append({
            "case_id": case_id,
            "query": query,
            "category": category,
            "status": status,
            "is_ok": is_ok,
            "num_citations": num_citations,
            "citation_doc_count": len(citation_doc_ids),
            "domain_result_complete": bool(dr_complete),
            "latency_ms": round(elapsed_ms, 1),
        })

    report.executed_cases = n
    if n > 0:
        report.invoke_ok_rate = ok_count / n
        report.citations_gte2_rate = citations_gte2 / n
        report.citations_gte3_rate = citations_gte3 / n
        report.domain_result_complete_rate = domain_result_complete / n
        report.latency_p50_ms = _percentile(latencies, 0.5)
        report.latency_p95_ms = _percentile(latencies, 0.95)

    return report


# ---- 输出与入口 ----

def _print_search_report(report: EvalReport) -> None:
    print(f"cases={report.executed_cases} (skipped={report.skipped_cases} errors={report.error_cases})")
    print(f"Top1DocHit={report.top1_doc_hit:.4f}")
    print(f"AdjacentChunkRate={report.adjacent_chunk_rate:.4f}")
    print(f"CrossDocCitationRate={report.cross_doc_citation_rate:.4f}")
    for k, metrics in sorted(report.k_metrics.items()):
        parts = [f"{name.replace('_', ' ').title().replace(' ', '')}@{k}={val:.4f}" for name, val in sorted(metrics.items())]
        print("  ".join(parts))


def _print_invoke_report(report: EvalReport) -> None:
    print(f"cases={report.executed_cases} (skipped={report.skipped_cases} errors={report.error_cases})")
    print(f"InvokeOkRate={report.invoke_ok_rate:.4f}")
    print(f"Citations>=2 Rate={report.citations_gte2_rate:.4f}")
    print(f"Citations>=3 Rate={report.citations_gte3_rate:.4f}")
    print(f"DomainResultCompleteRate={report.domain_result_complete_rate:.4f}")
    print(f"Latency P50={report.latency_p50_ms:.1f}ms  P95={report.latency_p95_ms:.1f}ms")


def _print_threshold_result(report: EvalReport) -> None:
    if report.passed:
        print("\n[PASS] All thresholds met.")
    else:
        print("\n[FAIL] Threshold violations:")
        for f in report.failures:
            print(f"  - {f}")


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="KB Platform Eval Runner")
    parser.add_argument("--base-url", default=os.getenv("KB_EVAL_BASE_URL", "http://127.0.0.1:18080"))
    parser.add_argument("--input", default="evals/fixtures/queries.jsonl")
    parser.add_argument("--k", default="1,3,5")
    parser.add_argument("--timeout-sec", type=float, default=float(os.getenv("KB_EVAL_TIMEOUT_SEC", "30") or "30"))
    parser.add_argument("--mode", choices=["search", "invoke"], default="search",
                        help="search: 检索质量评测; invoke: /invoke 端到端业务评测")
    parser.add_argument("--output-json", default=None, help="输出评测报告 JSON 文件路径")
    parser.add_argument("--thresholds", default=None, help="验收门槛 JSON 文件路径")
    parser.add_argument("--check-thresholds", action="store_true", help="启用验收门槛检查")
    args = parser.parse_args(argv)

    if args.mode == "invoke":
        report = run_invoke_eval(args)
        _print_invoke_report(report)
    else:
        report = run_search_eval(args)
        _print_search_report(report)

    if args.check_thresholds:
        thresholds = _load_thresholds(args.thresholds)
        _check_thresholds(report, thresholds)
        _print_threshold_result(report)

    if args.output_json:
        output_path = args.output_json
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)
        print(f"\nReport saved to {output_path}")

    if report.executed_cases == 0:
        return 2
    if args.check_thresholds and not report.passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

