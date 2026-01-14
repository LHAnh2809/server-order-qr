# app/modules/auth/service.py
from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    sha256_text,
    utc_now,
)

from app.modules.auth.models import User, Role, UserRole, RefreshToken


def _unauth(detail: str = "trái phép"):
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


async def _get_user_by_email(db: AsyncSession, store_id: UUID, email: str) -> User | None:
    stmt = select(User).where(and_(User.store_id == store_id, User.email == email))
    return (await db.execute(stmt)).scalars().first()


async def _get_roles_of_user(db: AsyncSession, user_id: UUID) -> list[str]:
    """
    Lấy danh sách role name của user.
    """
    stmt = (
        select(Role.name)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user_id)
    )
    rows = (await db.execute(stmt)).all()
    return [r[0] for r in rows]


async def register(
    db: AsyncSession,
    *,
    store_id: UUID,
    email: str,
    password: str,
    full_name: str,
    phone: str | None,
    role_name: str,
) -> User:
    """
    Register user theo store.
    - unique(store_id, email)
    - gán role mặc định (theo store)
    """
    existing = await _get_user_by_email(db, store_id, email)
    if existing:
        raise HTTPException(status_code=409, detail="Email đã tồn tại trong cửa hàng này")

    # Tìm role trong store
    role_stmt = select(Role).where(and_(Role.store_id == store_id, Role.name == role_name))
    role = (await db.execute(role_stmt)).scalars().first()
    if not role:
        raise HTTPException(status_code=400, detail=f"Role '{role_name}' không tìm thấy trong cửa hàng")

    user = User(
        store_id=store_id,
        branch_id=None,
        email=email,
        phone=phone,
        full_name=full_name,
        password_hash=hash_password(password),
        status="ACTIVE",
        created_at=utc_now(),
        updated_at=utc_now(),
    )
    db.add(user)
    await db.flush()  # lấy user.id

    db.add(UserRole(user_id=user.id, role_id=role.id))
    await db.flush()

    return user


async def login(db: AsyncSession, *, store_id: UUID, email: str, password: str, request: Request) -> dict:
    user = await _get_user_by_email(db, store_id, email)
    if not user:
        _unauth("Invalid credentials")

    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User disabled")

    if not verify_password(password, user.password_hash):
        _unauth("Invalid credentials")

    roles = await _get_roles_of_user(db, user.id)

    access = create_access_token(subject=str(user.id), store_id=str(user.store_id), roles=roles)
    refresh, refresh_exp = create_refresh_token(subject=str(user.id), store_id=str(user.store_id))

    # Lưu HASH refresh token để revoke được
    token_hash = sha256_text(refresh)
    rt = RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=refresh_exp,
        revoked_at=None,
        created_at=utc_now(),
    )
    db.add(rt)

    return {"access_token": access, "refresh_token": refresh}


async def refresh_access(db: AsyncSession, *, refresh_token: str) -> dict:
    try:
        payload = decode_token(refresh_token)
    except Exception:
        _unauth("Invalid refresh token")

    if payload.get("type") != "refresh":
        _unauth("Invalid token type")

    user_id = payload.get("sub")
    store_id = payload.get("store_id")
    if not user_id or not store_id:
        _unauth("Invalid refresh payload")

    # check hash trong DB
    token_hash = sha256_text(refresh_token)
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    rt = (await db.execute(stmt)).scalars().first()

    if not rt:
        _unauth("Refresh token not found")
    if rt.revoked_at is not None:
        _unauth("Refresh token revoked")
    if rt.expires_at <= utc_now():
        _unauth("Refresh token expired")

    user = await db.get(User, UUID(user_id))
    if not user or user.status != "ACTIVE":
        _unauth("User not found or disabled")

    roles = await _get_roles_of_user(db, user.id)

    access = create_access_token(subject=str(user.id), store_id=str(user.store_id), roles=roles)
    return {"access_token": access, "token_type": "bearer"}


async def logout(db: AsyncSession, *, refresh_token: str) -> None:
    """
    Revoke refresh token hiện tại (set revoked_at).
    """
    try:
        payload = decode_token(refresh_token)
    except Exception:
        return

    if payload.get("type") != "refresh":
        return

    token_hash = sha256_text(refresh_token)
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .values(revoked_at=utc_now())
    )


async def logout_all(db: AsyncSession, *, user_id: UUID) -> None:
    """
    Revoke toàn bộ refresh tokens của user.
    """
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id)
        .values(revoked_at=utc_now())
    )


async def change_password(db: AsyncSession, *, user: User, old_password: str, new_password: str) -> None:
    if not verify_password(old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Old password incorrect")

    user.password_hash = hash_password(new_password)
    user.updated_at = utc_now()

    # đổi password => logout all thiết bị cho an toàn
    await logout_all(db, user_id=user.id)
