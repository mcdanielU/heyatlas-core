"""
Tests for JWT authentication module.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ["JWT_SECRET"] = "test-secret-key-for-testing-only"

import pytest
import time
from fastapi import HTTPException
from shared.auth.jwt_handler import (
    create_access_token, decode_access_token,
    get_password_hash, verify_password,
)


class TestJWT:
    def test_create_and_decode_token(self):
        token = create_access_token({"sub": "user-123", "email": "test@test.com"})
        payload = decode_access_token(token)
        assert payload["sub"] == "user-123"
        assert payload["email"] == "test@test.com"

    def test_token_has_expiration(self):
        token = create_access_token({"sub": "user-123"})
        payload = decode_access_token(token)
        assert "exp" in payload
        assert "iat" in payload
        assert payload["exp"] > payload["iat"]

    def test_invalid_token_rejected(self):
        with pytest.raises(HTTPException) as exc_info:
            decode_access_token("invalid.token.here")
        assert exc_info.value.status_code == 401

    def test_tampered_token_rejected(self):
        token = create_access_token({"sub": "user-123"})
        # Tamper with the payload
        parts = token.split(".")
        tampered = parts[0] + "." + parts[1] + "x" + "." + parts[2]
        with pytest.raises(HTTPException):
            decode_access_token(tampered)

    def test_malformed_token_rejected(self):
        with pytest.raises(HTTPException):
            decode_access_token("not-a-jwt")


class TestPasswordHashing:
    def test_hash_and_verify(self):
        password = "mySecurePassword123!"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed)

    def test_wrong_password_rejected(self):
        hashed = get_password_hash("correctPassword")
        assert not verify_password("wrongPassword", hashed)

    def test_hash_is_different_each_time(self):
        """Ensures salt is applied (no two hashes are the same)."""
        h1 = get_password_hash("same-password")
        h2 = get_password_hash("same-password")
        assert h1 != h2

    def test_empty_password_handled(self):
        hashed = get_password_hash("")
        assert verify_password("", hashed)
        assert not verify_password("not-empty", hashed)

    def test_invalid_hash_returns_false(self):
        assert not verify_password("password", "invalid-hash-format")
