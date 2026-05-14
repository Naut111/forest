from __future__ import annotations

"""文件流哈希计算。

职责：
- 以流式方式计算 sha256，避免一次性读入大文件

生产化要点：
- 需支持多算法与更大的分片参数配置

TODO：
- 支持多种哈希算法与断点续算
- 删除合规：可选安全擦除校验与完整性证明
"""

import hashlib
from typing import BinaryIO


def sha256_stream(stream: BinaryIO, *, chunk_size: int = 1024 * 1024) -> str:
    hasher = hashlib.sha256()
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        hasher.update(chunk)
    return hasher.hexdigest()
