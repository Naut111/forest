from __future__ import annotations

"""文件名冲突处理。

职责：
- 在同目录下生成不冲突的文件名（重命名策略）

生产化要点：
- 需要与幂等与覆盖策略协同，避免并发冲突

TODO：
- 支持更多策略（覆盖/跳过/保留版本号）
- 多租户并发冲突的审计与告警
"""

import os
from typing import Iterable


def resolve_name_conflict(name: str, existing_names: Iterable[str]) -> str:
    if name not in existing_names:
        return name
    base, ext = os.path.splitext(name)
    counter = 1
    while True:
        candidate = f"{base}_{counter}{ext}"
        if candidate not in existing_names:
            return candidate
        counter += 1
