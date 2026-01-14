# app/common/utils/strings.py
import re
import secrets
import string

_slug_re = re.compile(r"[^a-z0-9]+")

def slugify(s: str) -> str:
    """Tạo slug đơn giản."""
    s = s.strip().lower()
    s = _slug_re.sub("-", s).strip("-")
    return s

def random_code(n: int = 6, digits_only: bool = True) -> str:
    """
    Sinh OTP/code.
    - digits_only: chỉ số (phù hợp OTP)
    """
    alphabet = string.digits if digits_only else (string.ascii_uppercase + string.digits)
    return "".join(secrets.choice(alphabet) for _ in range(n))
