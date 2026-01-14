# app/modules/auth/schemas.py
from pydantic import BaseModel, EmailStr, Field
from uuid import UUID

class RegisterRequest(BaseModel):
    store_id: UUID
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    full_name: str
    phone: str | None = None

    # role mặc định cho user mới (tuỳ bạn)
    role_name: str = "STAFF"  # OWNER/STAFF/KITCHEN...


class LoginRequest(BaseModel):
    store_id: UUID
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: UUID
    store_id: UUID
    email: EmailStr
    full_name: str
    phone: str | None
    status: str
    roles: list[str]


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=128)
