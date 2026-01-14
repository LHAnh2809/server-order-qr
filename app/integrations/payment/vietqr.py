#generate VietQR code
# app/integrations/payment/vietqr.py
from dataclasses import dataclass
from urllib.parse import quote

@dataclass
class VietQRPayload:
    """
    Payload cho QR thanh toán.
    Thực tế VietQR/EMVCo có spec chi tiết; bạn có thể thay hàm build theo spec bạn dùng.
    Ở đây cung cấp template để bạn gắn "bank_code/account/amount/message".
    """
    bank_code: str
    account_no: str
    amount: int | None = None
    message: str | None = None

def build_vietqr_deeplink(p: VietQRPayload) -> str:
    """
    Nhiều bên dùng deeplink/URL để render QR (tuỳ provider).
    Ở đây trả về query-string kiểu template để frontend gọi service tạo QR image.
    """
    qs = f"bank={quote(p.bank_code)}&acc={quote(p.account_no)}"
    if p.amount is not None:
        qs += f"&amount={p.amount}"
    if p.message:
        qs += f"&message={quote(p.message)}"
    return f"vietqr://pay?{qs}"
