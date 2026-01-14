#async engine + sessionmaker
# app/db/session.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.config import settings

# Async engine: mọi query đều đi qua AsyncSession
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # tự test connection trước khi dùng
    echo=False,          # bật True khi cần debug SQL
)

# async_sessionmaker tạo session "rẻ", dùng theo request
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # tránh bị expire object sau commit
)

async def get_db() -> AsyncSession:
    """
    Dependency cho FastAPI:
    Mỗi request lấy 1 session, xong request tự đóng.
    """
    async with AsyncSessionLocal() as session:
        yield session
