"""Tests for at-rest file encryption."""

from __future__ import annotations

import os
import tempfile
from unittest.mock import patch

import pytest


class TestEncryption:
    """Test AES-256-GCM encrypt/decrypt cycle.

    Requires the `cryptography` package. Tests are skipped if not installed.
    """

    @pytest.fixture(autouse=True)
    def _set_key(self):
        with patch.dict(os.environ, {"KB_ENCRYPTION_KEY": "test-secret-key-12345"}):
            yield

    def _try_import(self):
        try:
            import cryptography  # noqa: F401
            return True
        except ImportError:
            return False

    def test_encrypt_decrypt_roundtrip(self):
        if not self._try_import():
            pytest.skip("cryptography not installed")
        from app.storage.encryption import encrypt_bytes, decrypt_bytes

        original = b"hello world, this is sensitive data! " * 100
        encrypted = encrypt_bytes(original)
        assert encrypted != original
        assert len(encrypted) > len(original)

        decrypted = decrypt_bytes(encrypted)
        assert decrypted == original

    def test_different_encryptions_differ(self):
        if not self._try_import():
            pytest.skip("cryptography not installed")
        from app.storage.encryption import encrypt_bytes

        data = b"same content"
        enc1 = encrypt_bytes(data)
        enc2 = encrypt_bytes(data)
        assert enc1 != enc2  # different salt/nonce each time

    def test_encrypt_decrypt_file(self):
        if not self._try_import():
            pytest.skip("cryptography not installed")
        from app.storage.encryption import encrypt_file, decrypt_file

        original = b"file content for encryption test"
        with tempfile.NamedTemporaryFile(delete=False, suffix=".dat") as f:
            f.write(original)
            path = f.name

        try:
            encrypt_file(path)
            with open(path, "rb") as f:
                assert f.read() != original

            decrypt_file(path)
            with open(path, "rb") as f:
                assert f.read() == original
        finally:
            os.unlink(path)

    def test_tampered_data_fails(self):
        if not self._try_import():
            pytest.skip("cryptography not installed")
        from app.storage.encryption import encrypt_bytes, decrypt_bytes

        encrypted = encrypt_bytes(b"sensitive")
        tampered = bytearray(encrypted)
        tampered[-1] ^= 0xFF
        with pytest.raises(Exception):
            decrypt_bytes(bytes(tampered))

    def test_is_enabled_flag(self):
        from app.storage.encryption import is_encryption_enabled

        with patch.dict(os.environ, {"KB_ENCRYPTION_ENABLED": "true"}):
            assert is_encryption_enabled()
        with patch.dict(os.environ, {"KB_ENCRYPTION_ENABLED": "false"}):
            assert not is_encryption_enabled()

    def test_missing_key_raises(self):
        if not self._try_import():
            pytest.skip("cryptography not installed")
        from app.storage.encryption import encrypt_bytes

        with patch.dict(os.environ, {"KB_ENCRYPTION_KEY": ""}):
            with pytest.raises(RuntimeError, match="KB_ENCRYPTION_KEY"):
                encrypt_bytes(b"data")
