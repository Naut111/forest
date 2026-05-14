from __future__ import annotations

"""本地文件存储（写入文件系统）与路径管理。

职责：
- 文件名清洗、存储路径生成、流式写入与哈希计算

生产化要点：
- 需要支持分层存储、对象存储兼容与权限控制

TODO：
- 增加路径访问控制与生命周期清理
- 删除合规：保留期与不可恢复删除策略
"""

import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO, Optional


def sanitize_filename(filename: str) -> str:
    if not filename:
        return ""
    filename = re.sub(r"[\x00-\x1F\x7F]", "", filename)
    return (
        filename.replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace("*", "_")
        .replace("?", "_")
        .replace('"', "_")
        .replace("<", "_")
        .replace(">", "_")
        .replace("|", "_")
    )


@dataclass(frozen=True)
class StorageConfig:
    root_path: str


class FileStorageManager:
    def __init__(self, config: StorageConfig) -> None:
        self.root_path = os.path.abspath(config.root_path)
        self._ensure_directory(self.root_path)

    def _ensure_directory(self, directory_path: str) -> None:
        Path(directory_path).mkdir(parents=True, exist_ok=True)

    def build_file_path(
        self,
        *,
        tenant_id: str,
        space_id: str,
        file_id: str,
        original_name: str,
        now: Optional[datetime] = None,
    ) -> str:
        safe_name = sanitize_filename(original_name)
        now = now or datetime.now(timezone.utc)
        bucket = Path(self.root_path) / "tenants" / tenant_id / "spaces" / space_id / "files"
        bucket = bucket / now.strftime("%Y") / now.strftime("%m") / f"{file_id}-{safe_name}"
        return str(bucket / f"original{Path(safe_name).suffix}")

    def save_stream(self, *, target_path: str, stream: BinaryIO) -> str:
        self._ensure_directory(str(Path(target_path).parent))
        with tempfile.NamedTemporaryFile(delete=False, dir=str(Path(target_path).parent)) as tmp:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                tmp.write(chunk)
            tmp.flush()
            os.fsync(tmp.fileno())
            temp_path = tmp.name
        os.replace(temp_path, target_path)
        return target_path

    def save_stream_with_hash(self, *, target_path: str, stream: BinaryIO) -> tuple[str, str, int]:
        import hashlib

        self._ensure_directory(str(Path(target_path).parent))
        hasher = hashlib.sha256()
        size_bytes = 0
        with tempfile.NamedTemporaryFile(delete=False, dir=str(Path(target_path).parent)) as tmp:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                hasher.update(chunk)
                size_bytes += len(chunk)
                tmp.write(chunk)
            tmp.flush()
            os.fsync(tmp.fileno())
            temp_path = tmp.name
        os.replace(temp_path, target_path)

        # At-rest encryption (transparent, opt-in via KB_ENCRYPTION_ENABLED)
        from .encryption import is_encryption_enabled, encrypt_file
        if is_encryption_enabled():
            encrypt_file(target_path)

        return target_path, hasher.hexdigest(), size_bytes

    def read_file(self, path: str) -> bytes:
        """Read a stored file, decrypting transparently if encryption is enabled."""
        from .encryption import is_encryption_enabled, decrypt_bytes
        with open(path, "rb") as f:
            data = f.read()
        if is_encryption_enabled():
            try:
                return decrypt_bytes(data)
            except Exception:
                return data
        return data
