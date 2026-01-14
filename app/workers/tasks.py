#job: send otp, deduct stock, snapshot reports
# app/workers/tasks.py
from app.workers.celery_app import celery_app

@celery_app.task(name="send_otp_email")
def send_otp_email(to_email: str, code: str):
    """
    Ví dụ task gửi OTP qua email.
    Thực tế bạn gọi integrations/email/client.py ở đây.
    """
    # TODO: gọi SMTPEmailClient / SendGrid
    print(f"[send_otp_email] to={to_email}, code={code}")
    return True

@celery_app.task(name="deduct_stock")
def deduct_stock(order_id: str):
    """
    Ví dụ task trừ kho sau khi order paid.
    Thực tế: bạn sẽ mở AsyncSession và update các bảng kho/recipe.
    """
    print(f"[deduct_stock] order_id={order_id}")
    return True
