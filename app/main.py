#tạo fastAPI app, include rauters
# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.logging import setup_logging
from app.exceptions import register_exception_handlers
from app.config import settings

# Routers
from app.modules.auth.router import router as auth_router
from app.modules.orders.router import router as orders_router
from app.core.realtime import create_socketio_app

def create_app() -> FastAPI:
    setup_logging()

    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS (cho web / mobile)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # production thì giới hạn lại
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    # Healthcheck
    @app.get("/health")
    async def health():
        return {"status": "ok"}

    # API routers
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(orders_router, prefix="/api/v1")
    return app

fastapi_app = create_app()
app = create_socketio_app(fastapi_app)
