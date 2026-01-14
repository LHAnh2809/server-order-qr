#ghi audit_log
# app/core/audit.py
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Any
import json
import time

async def write_audit_log(
    db: AsyncSession,
    *,
    actor_user_id: Optional[str],
    action: str,
    entity: Optional[str] = None,
    entity_id: Optional[str] = None,
    meta: Optional[dict[str, Any]] = None,
):
    """
    Ghi audit log vào DB.
    TODO: thay bằng model AuditLog thật của bạn.
    """
    meta_json = json.dumps(meta or {}, ensure_ascii=False)

    # Ví dụ ORM:
    # log = AuditLog(
    #   actor_user_id=actor_user_id,
    #   action=action,
    #   entity=entity,
    #   entity_id=entity_id,
    #   meta=meta_json
    # )
    # db.add(log)

    # Nếu bạn chưa có model, có thể execute raw SQL tạm:
    # await db.execute(text("INSERT INTO audit_log (...) VALUES (...)"), {...})

    # NOTE: không commit ở đây nếu bạn muốn audit nằm trong transaction chung.
    return

class AuditMiddleware:
    """
    Middleware audit cơ bản:
    - log request path/method/status
    - meta: ip, user-agent, latency
    - Bạn có thể nâng cấp: log body (cẩn thận dữ liệu nhạy cảm)
    """
    def __init__(self, app, db_session_getter):
        self.app = app
        self.get_db = db_session_getter  # function returning async generator (get_db)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        start = time.time()
        request = Request(scope, receive=receive)

        # chạy request và bắt status code
        status_code_holder = {"code": 500}

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                status_code_holder["code"] = message["status"]
            await send(message)

        await self.app(scope, receive, send_wrapper)

        latency_ms = int((time.time() - start) * 1000)
        ip = request.client.host if request.client else "unknown"
        ua = request.headers.get("user-agent", "")

        # NOTE: actor_user_id nếu muốn thì decode JWT ở đây (tốn công),
        # thường audit chi tiết sẽ làm ở service layer thay vì middleware.

        # Ghi audit “thô”
        async for db in self.get_db():
            try:
                await write_audit_log(
                    db,
                    actor_user_id=None,
                    action="http.request",
                    entity="http",
                    entity_id=None,
                    meta={
                        "method": request.method,
                        "path": request.url.path,
                        "status": status_code_holder["code"],
                        "ip": ip,
                        "ua": ua,
                        "latency_ms": latency_ms,
                    },
                )
                await db.commit()
            except Exception:
                await db.rollback()
            break
