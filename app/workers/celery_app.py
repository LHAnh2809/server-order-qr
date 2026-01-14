#celery config
# app/workers/celery_app.py
from celery import Celery
from app.config import settings

"""
Celery dùng cho job nền:
- gửi OTP/email
- trừ kho sau thanh toán
- snapshot báo cáo
"""

# Bạn set BROKER/RESULT trong .env nếu dùng
# CELERY_BROKER_URL=redis://localhost:6379/0
# CELERY_RESULT_BACKEND=redis://localhost:6379/1

BROKER = getattr(settings, "CELERY_BROKER_URL", "redis://localhost:6379/0")
BACKEND = getattr(settings, "CELERY_RESULT_BACKEND", "redis://localhost:6379/1")

celery_app = Celery(
    "order_qr",
    broker=BROKER,
    backend=BACKEND,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Ho_Chi_Minh",
    enable_utc=True,
)
