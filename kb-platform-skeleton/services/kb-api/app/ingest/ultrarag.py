from __future__ import annotations

"""
UltraRAG 入库适配（本地语料 + 重新索引）。

职责：
- 将本地文件转为 UltraRAG corpus JSONL 记录
- 可选触发索引重建命令（由环境变量配置）

生产化要点：
- 需控制索引重建频率与并发，避免与检索服务抢占资源

TODO：
- 接入更稳健的文本抽取与编码识别，支持大文件增量入库
- 删除合规：本地语料与索引回收策略
"""

import json
import logging
import os
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

from ..core.utils import sha256_text

LOGGER = logging.getLogger("kb.ingest.ultrarag")


@dataclass(frozen=True)
class UltraRagIngestConfig:
    corpus_path: str
    index_command: str
    index_workdir: str
    index_timeout_sec: float
    max_chars: int


def load_ingest_config() -> UltraRagIngestConfig:
    return UltraRagIngestConfig(
        corpus_path=os.getenv("ULTRARAG_CORPUS_PATH", "").strip(),
        index_command=os.getenv("ULTRARAG_INDEX_COMMAND", "").strip(),
        index_workdir=os.getenv("ULTRARAG_INDEX_WORKDIR", "").strip() or ".",
        index_timeout_sec=float(os.getenv("ULTRARAG_INDEX_TIMEOUT_SEC", "600") or "600"),
        max_chars=int(os.getenv("ULTRARAG_MAX_CHARS", "50000") or "50000"),
    )


def _read_text(file_path: str, max_chars: int) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read(max_chars + 1)
    return text[:max_chars]


def _append_corpus_record(corpus_path: str, record: Dict[str, object]) -> None:
    path = Path(corpus_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False)
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def _run_index_command(command: str, workdir: str, timeout_sec: float) -> None:
    if not command:
        LOGGER.warning("ULTRARAG_INDEX_COMMAND not set; corpus updated without reindex")
        return
    args = shlex.split(command)
    proc = subprocess.run(
        args,
        cwd=workdir,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_sec,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "ultrarag index command failed")


def ingest_file(
    *,
    file_path: str,
    dataset_id: str,
    file_version_id: str,
    attributes: Optional[Dict[str, str]] = None,
    corpus_path: Optional[str] = None,
    index_command: Optional[str] = None,
    index_workdir: Optional[str] = None,
) -> str:
    cfg = load_ingest_config()
    corpus = (corpus_path or cfg.corpus_path).strip()
    if not corpus:
        raise RuntimeError("ULTRARAG_CORPUS_PATH is required for ultrarag ingest")
    text = _read_text(file_path, cfg.max_chars)
    if not text:
        raise RuntimeError("file content is empty or not readable as text")
    record_id = sha256_text(f"{file_version_id}:{dataset_id}")
    record = {
        "id": record_id,
        "contents": text,
        "dataset_id": dataset_id,
        "source_path": file_path,
    }
    if attributes:
        record["metadata"] = attributes
    _append_corpus_record(corpus, record)
    _run_index_command(
        index_command or cfg.index_command,
        index_workdir or cfg.index_workdir,
        cfg.index_timeout_sec,
    )
    return record_id
