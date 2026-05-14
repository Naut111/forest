from __future__ import annotations

"""Evaluation metrics — Recall@K, MRR, NDCG, and experiment tracking.

Provides:
- Offline evaluation: run a benchmark suite against the search API
- Online metrics: track per-query relevance signals from feedback
- Experiment tracking: A/B tag queries for pipeline comparison
- Metrics dashboard: aggregate statistics with time-series support

Environment variables:
- KB_EVAL_ENABLED: true/false (default: true)
- KB_EVAL_DB_PATH: SQLite path (default: ./data/kb_eval.db)
"""

import json
import logging
import math
import os
import sqlite3
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

LOGGER = logging.getLogger("kb.evaluation")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS eval_runs (
    run_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    dataset_id TEXT NOT NULL DEFAULT '',
    pipeline TEXT NOT NULL DEFAULT '',
    ab_tag TEXT NOT NULL DEFAULT '',
    config_json TEXT NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'PENDING',
    total_queries INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    finished_at TEXT,
    metrics_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_eval_runs_status ON eval_runs(status);

CREATE TABLE IF NOT EXISTS eval_queries (
    query_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    query_text TEXT NOT NULL,
    expected_doc_ids_json TEXT NOT NULL DEFAULT '[]',
    retrieved_doc_ids_json TEXT NOT NULL DEFAULT '[]',
    scores_json TEXT NOT NULL DEFAULT '[]',
    recall_at_1 REAL,
    recall_at_3 REAL,
    recall_at_5 REAL,
    recall_at_10 REAL,
    mrr REAL,
    ndcg_at_10 REAL,
    latency_ms REAL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES eval_runs(run_id)
);
CREATE INDEX IF NOT EXISTS idx_eval_queries_run ON eval_queries(run_id);

CREATE TABLE IF NOT EXISTS eval_online_signals (
    signal_id TEXT PRIMARY KEY,
    search_request_id TEXT NOT NULL,
    tenant_id TEXT NOT NULL DEFAULT '',
    query TEXT NOT NULL DEFAULT '',
    pipeline TEXT NOT NULL DEFAULT '',
    ab_tag TEXT NOT NULL DEFAULT '',
    retrieved_count INTEGER NOT NULL DEFAULT 0,
    clicked_count INTEGER NOT NULL DEFAULT 0,
    feedback_rating TEXT NOT NULL DEFAULT '',
    latency_ms REAL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_online_sig_ts ON eval_online_signals(created_at);
CREATE INDEX IF NOT EXISTS idx_online_sig_ab ON eval_online_signals(ab_tag, created_at);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class EvalMetrics:
    """Aggregate evaluation metrics."""
    recall_at_1: float = 0.0
    recall_at_3: float = 0.0
    recall_at_5: float = 0.0
    recall_at_10: float = 0.0
    mrr: float = 0.0
    ndcg_at_10: float = 0.0
    avg_latency_ms: float = 0.0
    total_queries: int = 0


@dataclass
class EvalRun:
    run_id: str
    name: str
    dataset_id: str
    pipeline: str
    ab_tag: str
    status: str
    total_queries: int
    created_at: str
    finished_at: Optional[str]
    metrics: EvalMetrics = field(default_factory=EvalMetrics)


def recall_at_k(expected: Set[str], retrieved: List[str], k: int) -> float:
    """Recall@K: fraction of expected documents found in top-K retrieved."""
    if not expected:
        return 0.0
    top_k = set(retrieved[:k])
    return len(expected & top_k) / len(expected)


def mrr_score(expected: Set[str], retrieved: List[str]) -> float:
    """Mean Reciprocal Rank: 1/rank of the first relevant document."""
    for i, doc_id in enumerate(retrieved):
        if doc_id in expected:
            return 1.0 / (i + 1)
    return 0.0


def dcg_at_k(relevances: List[float], k: int) -> float:
    """Discounted Cumulative Gain at K."""
    dcg = 0.0
    for i, rel in enumerate(relevances[:k]):
        dcg += rel / math.log2(i + 2)
    return dcg


def ndcg_at_k(expected: Set[str], retrieved: List[str], k: int) -> float:
    """Normalized DCG@K (binary relevance)."""
    relevances = [1.0 if doc in expected else 0.0 for doc in retrieved[:k]]
    ideal = sorted(relevances, reverse=True)
    ideal_dcg = dcg_at_k(ideal, k)
    if ideal_dcg == 0:
        return 0.0
    return dcg_at_k(relevances, k) / ideal_dcg


class EvaluationManager:
    """Evaluation metrics computation and storage."""

    def __init__(self, db_path: Optional[str] = None, enabled: Optional[bool] = None) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_EVAL_ENABLED", "true") or "true").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._db_path = db_path or os.getenv("KB_EVAL_DB_PATH", "./data/kb_eval.db")
        self._lock = threading.Lock()
        if self.enabled:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(_SCHEMA)
            conn.commit()
        finally:
            conn.close()

    def create_run(
        self, *, name: str, dataset_id: str = "", pipeline: str = "",
        ab_tag: str = "", config: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Create a new evaluation run. Returns run_id."""
        run_id = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO eval_runs
                       (run_id, name, dataset_id, pipeline, ab_tag, config_json,
                        status, total_queries, created_at, finished_at, metrics_json)
                       VALUES (?,?,?,?,?,?,'PENDING',0,?,NULL,'{}')""",
                    (run_id, name, dataset_id, pipeline, ab_tag,
                     json.dumps(config or {}, ensure_ascii=False), now),
                )
                conn.commit()
            finally:
                conn.close()
        return run_id

    def record_query_result(
        self, *, run_id: str, query_text: str,
        expected_doc_ids: List[str], retrieved_doc_ids: List[str],
        scores: Optional[List[float]] = None, latency_ms: float = 0.0,
    ) -> Dict[str, float]:
        """Record a single query evaluation result and compute per-query metrics."""
        expected_set = set(expected_doc_ids)
        r1 = recall_at_k(expected_set, retrieved_doc_ids, 1)
        r3 = recall_at_k(expected_set, retrieved_doc_ids, 3)
        r5 = recall_at_k(expected_set, retrieved_doc_ids, 5)
        r10 = recall_at_k(expected_set, retrieved_doc_ids, 10)
        mrr = mrr_score(expected_set, retrieved_doc_ids)
        ndcg = ndcg_at_k(expected_set, retrieved_doc_ids, 10)

        query_id = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO eval_queries
                       (query_id, run_id, query_text, expected_doc_ids_json,
                        retrieved_doc_ids_json, scores_json,
                        recall_at_1, recall_at_3, recall_at_5, recall_at_10,
                        mrr, ndcg_at_10, latency_ms, created_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (query_id, run_id, query_text,
                     json.dumps(expected_doc_ids), json.dumps(retrieved_doc_ids),
                     json.dumps(scores or []),
                     r1, r3, r5, r10, mrr, ndcg, latency_ms, now),
                )
                conn.execute(
                    "UPDATE eval_runs SET total_queries=total_queries+1, status='RUNNING', finished_at=NULL WHERE run_id=?",
                    (run_id,),
                )
                conn.commit()
            finally:
                conn.close()

        return {"recall@1": r1, "recall@3": r3, "recall@5": r5,
                "recall@10": r10, "mrr": mrr, "ndcg@10": ndcg}

    def finalize_run(self, run_id: str) -> EvalMetrics:
        """Compute aggregate metrics for a completed run."""
        conn = self._connect()
        try:
            row = conn.execute(
                """SELECT
                    COUNT(*) as n,
                    AVG(recall_at_1) as r1, AVG(recall_at_3) as r3,
                    AVG(recall_at_5) as r5, AVG(recall_at_10) as r10,
                    AVG(mrr) as mrr, AVG(ndcg_at_10) as ndcg,
                    AVG(latency_ms) as lat
                   FROM eval_queries WHERE run_id=?""",
                (run_id,),
            ).fetchone()

            metrics = EvalMetrics(
                recall_at_1=round(row["r1"] or 0, 4),
                recall_at_3=round(row["r3"] or 0, 4),
                recall_at_5=round(row["r5"] or 0, 4),
                recall_at_10=round(row["r10"] or 0, 4),
                mrr=round(row["mrr"] or 0, 4),
                ndcg_at_10=round(row["ndcg"] or 0, 4),
                avg_latency_ms=round(row["lat"] or 0, 1),
                total_queries=row["n"] or 0,
            )

            now = _now_iso()
            metrics_json = json.dumps({
                "recall@1": metrics.recall_at_1,
                "recall@3": metrics.recall_at_3,
                "recall@5": metrics.recall_at_5,
                "recall@10": metrics.recall_at_10,
                "mrr": metrics.mrr,
                "ndcg@10": metrics.ndcg_at_10,
                "avg_latency_ms": metrics.avg_latency_ms,
            })

            with self._lock:
                conn.execute(
                    "UPDATE eval_runs SET status='DONE', finished_at=?, metrics_json=? WHERE run_id=?",
                    (now, metrics_json, run_id),
                )
                conn.commit()

            return metrics
        finally:
            conn.close()

    def get_run(self, run_id: str) -> Optional[EvalRun]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM eval_runs WHERE run_id=?", (run_id,)).fetchone()
            if not row:
                return None
            m = json.loads(row["metrics_json"] or "{}")
            return EvalRun(
                run_id=row["run_id"],
                name=row["name"],
                dataset_id=row["dataset_id"],
                pipeline=row["pipeline"],
                ab_tag=row["ab_tag"],
                status=row["status"],
                total_queries=row["total_queries"],
                created_at=row["created_at"],
                finished_at=row["finished_at"],
                metrics=EvalMetrics(
                    recall_at_1=m.get("recall@1", 0),
                    recall_at_3=m.get("recall@3", 0),
                    recall_at_5=m.get("recall@5", 0),
                    recall_at_10=m.get("recall@10", 0),
                    mrr=m.get("mrr", 0),
                    ndcg_at_10=m.get("ndcg@10", 0),
                    avg_latency_ms=m.get("avg_latency_ms", 0),
                    total_queries=row["total_queries"],
                ),
            )
        finally:
            conn.close()

    def list_runs(self, limit: int = 50) -> List[EvalRun]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM eval_runs ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
            results = []
            for row in rows:
                m = json.loads(row["metrics_json"] or "{}")
                results.append(EvalRun(
                    run_id=row["run_id"],
                    name=row["name"],
                    dataset_id=row["dataset_id"],
                    pipeline=row["pipeline"],
                    ab_tag=row["ab_tag"],
                    status=row["status"],
                    total_queries=row["total_queries"],
                    created_at=row["created_at"],
                    finished_at=row["finished_at"],
                    metrics=EvalMetrics(
                        recall_at_1=m.get("recall@1", 0),
                        recall_at_3=m.get("recall@3", 0),
                        recall_at_5=m.get("recall@5", 0),
                        recall_at_10=m.get("recall@10", 0),
                        mrr=m.get("mrr", 0),
                        ndcg_at_10=m.get("ndcg@10", 0),
                        avg_latency_ms=m.get("avg_latency_ms", 0),
                        total_queries=row["total_queries"],
                    ),
                ))
            return results
        finally:
            conn.close()

    def record_online_signal(
        self, *, search_request_id: str, tenant_id: str = "",
        query: str = "", pipeline: str = "", ab_tag: str = "",
        retrieved_count: int = 0, clicked_count: int = 0,
        feedback_rating: str = "", latency_ms: float = 0.0,
    ) -> None:
        """Record an online evaluation signal from production traffic."""
        if not self.enabled:
            return
        signal_id = uuid.uuid4().hex
        now = _now_iso()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """INSERT INTO eval_online_signals
                       (signal_id, search_request_id, tenant_id, query, pipeline,
                        ab_tag, retrieved_count, clicked_count, feedback_rating,
                        latency_ms, created_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (signal_id, search_request_id, tenant_id, query, pipeline,
                     ab_tag, retrieved_count, clicked_count, feedback_rating,
                     latency_ms, now),
                )
                conn.commit()
            finally:
                conn.close()

    def get_online_stats(
        self, *, ab_tag: str = "", since: str = "", until: str = "",
    ) -> Dict[str, Any]:
        """Get aggregate online evaluation statistics."""
        conn = self._connect()
        try:
            conditions = []
            params: List[Any] = []
            if ab_tag:
                conditions.append("ab_tag = ?")
                params.append(ab_tag)
            if since:
                conditions.append("created_at >= ?")
                params.append(since)
            if until:
                conditions.append("created_at <= ?")
                params.append(until)

            where = " AND ".join(conditions) if conditions else "1=1"
            row = conn.execute(
                f"""SELECT
                    COUNT(*) as total,
                    AVG(latency_ms) as avg_lat,
                    AVG(retrieved_count) as avg_retrieved,
                    SUM(clicked_count) as total_clicks,
                    SUM(CASE WHEN feedback_rating='up' THEN 1 ELSE 0 END) as thumbs_up,
                    SUM(CASE WHEN feedback_rating='down' THEN 1 ELSE 0 END) as thumbs_down
                   FROM eval_online_signals WHERE {where}""",
                params,
            ).fetchone()

            total = row["total"] or 0
            up = row["thumbs_up"] or 0
            down = row["thumbs_down"] or 0
            return {
                "total_queries": total,
                "avg_latency_ms": round(row["avg_lat"] or 0, 1),
                "avg_retrieved": round(row["avg_retrieved"] or 0, 1),
                "total_clicks": row["total_clicks"] or 0,
                "thumbs_up": up,
                "thumbs_down": down,
                "satisfaction_rate": round(up / max(1, up + down), 4),
                "ab_tag": ab_tag,
            }
        finally:
            conn.close()


_eval_manager: Optional[EvaluationManager] = None
_eval_lock = threading.Lock()


def get_evaluation_manager() -> EvaluationManager:
    global _eval_manager
    if _eval_manager is not None:
        return _eval_manager
    with _eval_lock:
        if _eval_manager is None:
            _eval_manager = EvaluationManager()
    return _eval_manager
