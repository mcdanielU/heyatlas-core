"""
JWT authentication handler for all services.
"""

import os
import hashlib
import hmac
import base64
import json
import time
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

security = HTTPBearer(auto_error=False)

# Config
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-in-production-abc123xyz")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))


def _base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")


def _base64url_decode(data: str) -> bytes:
    padding = 4 - len(data) % 4
    if padding != 4:
        data += "=" * padding
    return base64.urlsafe_b64decode(data)


def _hmac_sign(message: str, secret: str) -> str:
    signature = hmac.new(
        secret.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256
    ).digest()
    return _base64url_encode(signature)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    header = {"alg": "HS256", "typ": "JWT"}
    payload = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=JWT_EXPIRATION_HOURS))
    payload["exp"] = int(expire.timestamp())
    payload["iat"] = int(datetime.now(timezone.utc).timestamp())

    header_encoded = _base64url_encode(json.dumps(header).encode("utf-8"))
    payload_encoded = _base64url_encode(json.dumps(payload).encode("utf-8"))
    message = f"{header_encoded}.{payload_encoded}"
    signature = _hmac_sign(message, JWT_SECRET)

    return f"{message}.{signature}"


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and verify a JWT access token."""
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Invalid token format")

        header_encoded, payload_encoded, signature = parts
        message = f"{header_encoded}.{payload_encoded}"

        expected_signature = _hmac_sign(message, JWT_SECRET)
        if not hmac.compare_digest(signature, expected_signature):
            raise ValueError("Invalid signature")

        payload = json.loads(_base64url_decode(payload_encoded))

        if "exp" in payload and payload["exp"] < time.time():
            raise ValueError("Token expired")

        return payload
    except (ValueError, json.JSONDecodeError, Exception) as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")


def get_password_hash(password: str) -> str:
    """Hash a password using SHA-256 with salt."""
    salt = os.urandom(16)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
    return _base64url_encode(salt) + ":" + _base64url_encode(hash_bytes)


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against a hash."""
    try:
        salt_str, hash_str = hashed.split(":")
        salt = _base64url_decode(salt_str)
        expected_hash = _base64url_decode(hash_str)
        actual_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
        return hmac.compare_digest(expected_hash, actual_hash)
    except (ValueError, Exception):
        return False


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
) -> Dict[str, Any]:
    """FastAPI dependency to get the current authenticated user from JWT."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    payload = decode_access_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    return {"user_id": user_id, "email": payload.get("email", "")}
