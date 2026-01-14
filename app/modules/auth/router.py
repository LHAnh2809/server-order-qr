# app/modules/auth/router.py
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import get_current_user

from app.modules.auth.schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    RefreshRequest,
    UserOut,
    ChangePasswordRequest,
)
from app.modules.auth import service
from app.modules.auth.models import User

router = APIRouter(prefix="/auth", tags=["Auth"])

#đăng ký
@router.post("/register", response_model=UserOut)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    async with db.begin():
        user = await service.register(db, **body.model_dump())

        roles = await service._get_roles_of_user(db, user.id)

    return UserOut(
        id=user.id,
        store_id=user.store_id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        status=user.status,
        roles=roles,
    )

#đăng nhập
@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    async with db.begin():
        tokens = await service.login(db, **body.model_dump(), request=request)
    return TokenResponse(**tokens)

#tải lại token
@router.post("/refresh")
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    async with db.begin():
        return await service.refresh_access(db, refresh_token=body.refresh_token)

#đăng xuất
@router.post("/logout")
async def logout(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    async with db.begin():
        await service.logout(db, refresh_token=body.refresh_token)
    return {"success": True}


#đăng xuất tất cả
@router.post("/logout-all")
async def logout_all(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    async with db.begin():
        await service.logout_all(db, user_id=user.id)
    return {"success": True}

# thông tin user hiện tại
@router.get("/me", response_model=UserOut)
async def me(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    roles = await service._get_roles_of_user(db, user.id)
    return UserOut(
        id=user.id,
        store_id=user.store_id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        status=user.status,
        roles=roles,
    )

# đổi mật khẩu
@router.post("/change-password")
async def change_password(
    body: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    async with db.begin():
        await service.change_password(db, user=user, old_password=body.old_password, new_password=body.new_password)
    return {"success": True}
