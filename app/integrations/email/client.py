#gửi email (smtp/sendgrid)
# app/integrations/email/client.py
import smtplib
from email.mime.text import MIMEText
from app.config import settings

class SMTPEmailClient:
    """
    SMTP client tối giản.
    Nếu dùng SendGrid/Mailgun thì thay implementation.
    """
    def __init__(self, host: str, port: int, username: str, password: str, use_tls: bool = True):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls

    def send_text(self, to_email: str, subject: str, body: str, from_email: str):
        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = from_email
        msg["To"] = to_email

        with smtplib.SMTP(self.host, self.port) as server:
            if self.use_tls:
                server.starttls()
            server.login(self.username, self.password)
            server.send_message(msg)
