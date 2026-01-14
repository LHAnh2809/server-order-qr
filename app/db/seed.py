#seed roles/permissions/default data
# app/db/seed.py
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.db.session import AsyncSessionLocal

DEFAULT_ROLES = [
    ("owner", "Chủ quán"),
    ("staff", "Nhân viên"),
    ("kitchen", "Bếp"),
]

async def seed_roles(db: AsyncSession):
    """
    Seed role vào DB bằng raw SQL (an toàn khi chưa có ORM models).
    TODO: đổi sang ORM nếu bạn có model Role.
    """
    for code, name in DEFAULT_ROLES:
        await db.execute(
            text("""
                INSERT INTO role (code, name)
                VALUES (:code, :name)
                ON CONFLICT (code) DO NOTHING
            """),
            {"code": code, "name": name},
        )

async def main():
    async with AsyncSessionLocal() as db:
        async with db.begin():
            await seed_roles(db)

if __name__ == "__main__":
    asyncio.run(main())
