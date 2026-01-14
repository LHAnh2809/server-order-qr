#permission checker
# app/core/rbac.py
from fastapi import Depends, HTTPException, status
from typing import Iterable, Callable, Any

from app.dependencies import get_current_user

def require_roles(*roles: str):
    """
    Check role_code của user.
    Ví dụ:
      @router.get(..., dependencies=[Depends(require_roles("owner","staff"))])
    """
    async def _dep(user=Depends(get_current_user)):
        role_code = getattr(user, "role_code", None)
        if role_code not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cấm")
        return user
    return _dep


def require_permissions(*perms: str):
    """
    Check permission list của user.
    Bạn có thể:
    - lưu perms dạng list trong JWT payload
    - hoặc join DB ra permissions
    """
    async def _dep(user=Depends(get_current_user)):
        user_perms: Iterable[str] = getattr(user, "permissions", []) or []
        missing = [p for p in perms if p not in user_perms]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Thiếu quyền: {', '.join(missing)}",
            )
        return user
    return _dep
