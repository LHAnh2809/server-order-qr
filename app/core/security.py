# app/core/security.py
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Optional
import hashlib
import secrets

from jose import jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash mật khẩu để lưu DB (bcrypt)."""
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """Verify password với bcrypt hash."""
    return pwd_context.verify(password, hashed)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def sha256_text(s: str) -> str:
    """Hash refresh token để lưu DB (không lưu token thô)."""
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def create_access_token(*, subject: str, store_id: str, roles: list[str]) -> str:
    """
    Access token sống ngắn.
    subject = user_id (UUID string)
    """
    now = utc_now()
    exp = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": "access",
        "store_id": store_id,
        "roles": roles,  # list role names
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(*, subject: str, store_id: str) -> tuple[str, datetime]:
    """
    Refresh token sống dài (stateless), nhưng ta lưu HASH vào DB để revoke.
    Return: (refresh_token, expires_at)
    """
    now = utc_now()
    exp = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    # thêm "rid" để token luôn unique
    rid = secrets.token_urlsafe(24)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": "refresh",
        "store_id": store_id,
        "rid": rid,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, exp


def decode_token(token: str) -> dict[str, Any]:
    """Decode & verify JWT."""
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
