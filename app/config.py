#đọc env
# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # DB: dùng asyncpg driver cho SQLAlchemy async
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/order_qr"

    # JWT
    JWT_SECRET_KEY: str = "change_me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # App
    APP_ENV: str = "dev"
    APP_NAME: str = "order_qr"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",  # env thừa không làm crash
    )

settings = Settings()
