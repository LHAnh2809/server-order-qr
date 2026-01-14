# app/common/utils/money.py
from decimal import Decimal, ROUND_HALF_UP

def to_decimal(amount: int | float | str | Decimal) -> Decimal:
    """Convert về Decimal để tính tiền an toàn."""
    return Decimal(str(amount))

def quantize_vnd(amount: Decimal) -> Decimal:
    """
    VND thường không có phần thập phân.
    Nếu bạn có đơn vị nhỏ hơn thì đổi lại rule ở đây.
    """
    return amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP)

def add(a, b) -> Decimal:
    return quantize_vnd(to_decimal(a) + to_decimal(b))

def mul(a, b) -> Decimal:
    return quantize_vnd(to_decimal(a) * to_decimal(b))
