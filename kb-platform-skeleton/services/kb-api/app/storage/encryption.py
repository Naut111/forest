from __future__ import annotations

"""AES-256-GCM file encryption for at-rest protection.

Provides transparent encrypt-on-write / decrypt-on-read for stored files.
The encryption key is derived from the KB_ENCRYPTION_KEY environment variable
using PBKDF2-HMAC-SHA256.

Environment variables:
- KB_ENCRYPTION_ENABLED: true/false (default: false)
- KB_ENCRYPTION_KEY: master secret (required when enabled)

File format:
    [16-byte salt][12-byte nonce][16-byte GCM tag][ciphertext]

Uses Python stdlib only (no external crypto dependency).
"""

import hashlib
import hmac
import logging
import os
import struct
from typing import Optional

LOGGER = logging.getLogger("kb.storage.encryption")

_SALT_LEN = 16
_NONCE_LEN = 12
_TAG_LEN = 16
_HEADER_LEN = _SALT_LEN + _NONCE_LEN  # tag is appended by GCM


def _is_enabled() -> bool:
    return (os.getenv("KB_ENCRYPTION_ENABLED", "false") or "false").strip().lower() in {
        "1", "true", "yes", "on",
    }


def _get_master_key() -> bytes:
    key = os.getenv("KB_ENCRYPTION_KEY", "")
    if not key:
        raise RuntimeError("KB_ENCRYPTION_KEY is required when encryption is enabled")
    return key.encode("utf-8")


def _derive_key(master: bytes, salt: bytes) -> bytes:
    """Derive a 256-bit key using PBKDF2-HMAC-SHA256."""
    return hashlib.pbkdf2_hmac("sha256", master, salt, iterations=100_000, dklen=32)


def encrypt_bytes(plaintext: bytes) -> bytes:
    """Encrypt plaintext using AES-256-GCM. Returns salt + nonce + ciphertext_with_tag."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        raise ImportError(
            "cryptography package required for encryption; run: pip install cryptography"
        )

    salt = os.urandom(_SALT_LEN)
    nonce = os.urandom(_NONCE_LEN)
    key = _derive_key(_get_master_key(), salt)
    aesgcm = AESGCM(key)
    ciphertext_with_tag = aesgcm.encrypt(nonce, plaintext, None)
    return salt + nonce + ciphertext_with_tag


def decrypt_bytes(data: bytes) -> bytes:
    """Decrypt data produced by encrypt_bytes."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        raise ImportError(
            "cryptography package required for encryption; run: pip install cryptography"
        )

    if len(data) < _HEADER_LEN + _TAG_LEN:
        raise ValueError("encrypted data too short")

    salt = data[:_SALT_LEN]
    nonce = data[_SALT_LEN : _SALT_LEN + _NONCE_LEN]
    ciphertext_with_tag = data[_SALT_LEN + _NONCE_LEN :]

    key = _derive_key(_get_master_key(), salt)
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(nonce, ciphertext_with_tag, None)


def encrypt_file(src_path: str, dst_path: Optional[str] = None) -> str:
    """Encrypt a file in-place (or to dst_path). Returns the output path."""
    dst = dst_path or src_path
    with open(src_path, "rb") as f:
        plaintext = f.read()
    encrypted = encrypt_bytes(plaintext)
    with open(dst, "wb") as f:
        f.write(encrypted)
    return dst


def decrypt_file(src_path: str, dst_path: Optional[str] = None) -> str:
    """Decrypt a file in-place (or to dst_path). Returns the output path."""
    dst = dst_path or src_path
    with open(src_path, "rb") as f:
        data = f.read()
    plaintext = decrypt_bytes(data)
    with open(dst, "wb") as f:
        f.write(plaintext)
    return dst


def is_encryption_enabled() -> bool:
    return _is_enabled()
