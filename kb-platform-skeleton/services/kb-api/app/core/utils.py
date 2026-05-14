from __future__ import annotations

"""通用工具函数。

职责：
- 提供哈希、字符串归一化、截断、分数与距离归一化

生产化要点：
- 保证算法与边界处理一致性，并补齐测试覆盖

TODO：
- 抽离为通用库并补齐单元测试
- 敏感字段脱敏与多租户审计辅助工具
"""

import hashlib
from datetime import datetime, timezone
from typing import Any, Iterable, Optional


def utcnow() -> datetime:
    """Return current UTC time as a timezone-aware datetime (replaces deprecated datetime.utcnow())."""
    return datetime.now(timezone.utc)


def sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def coerce_str(value: Any) -> Optional[str]:
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip() or None
    return str(value).strip() or None


def truncate(text: Optional[str], max_chars: int) -> Optional[str]:
    if not text:
        return None
    if max_chars <= 0:
        return None
    return text[:max_chars]


def normalize_score(value: Any) -> float:
    try:
        score = float(value)
    except Exception:
        return 0.0
    if score < 0:
        return 0.0
    if 0 <= score <= 1:
        return score
    if 1 < score <= 100:
        return score / 100.0
    return 1.0 / (1.0 + score)


def normalize_distance(value: Any) -> float:
    try:
        dist = float(value)
    except Exception:
        return 0.0
    if dist < 0:
        return 0.0
    if dist <= 1:
        return 1.0 - dist
    return 1.0 / (1.0 + dist)


def first_non_empty(values: Iterable[Any]) -> Optional[Any]:
    for v in values:
        if v is None:
            continue
        if isinstance(v, str) and not v.strip():
            continue
        return v
    return None
