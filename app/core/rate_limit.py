#tate limit otp/login/order spam
# app/core/rate_limit.py
import time
from dataclasses import dataclass
from fastapi import Request, HTTPException, status

@dataclass
class Bucket:
    """
    Token bucket đơn giản:
    - capacity: số request tối đa trong 1 cửa sổ
    - refill_seconds: bao lâu reset
    """
    capacity: int
    refill_seconds: int
    tokens: int
    last_refill: float

class InMemoryRateLimiter:
    """
    Rate limiter in-memory:
    - OK cho dev / 1 instance
    - Nếu scale nhiều instance => chuyển sang Redis
    """
    def __init__(self):
        self._buckets: dict[str, Bucket] = {}

    def _refill(self, b: Bucket):
        now = time.time()
        if now - b.last_refill >= b.refill_seconds:
            b.tokens = b.capacity
            b.last_refill = now

    def hit(self, key: str, capacity: int, refill_seconds: int):
        now = time.time()
        b = self._buckets.get(key)
        if not b:
            b = Bucket(capacity=capacity, refill_seconds=refill_seconds, tokens=capacity, last_refill=now)
            self._buckets[key] = b

        self._refill(b)

        if b.tokens <= 0:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Quá nhiều yêu cầu",
            )

        b.tokens -= 1

rate_limiter = InMemoryRateLimiter()

def rate_limit(capacity: int, refill_seconds: int, key_fn=None):
    """
    Dependency dùng trong router:
      @router.post("/auth/login", dependencies=[Depends(rate_limit(5, 60))])
    """
    async def _dep(request: Request):
        # Default key = IP + path
        if key_fn:
            key = key_fn(request)
        else:
            ip = request.client.host if request.client else "unknown"
            key = f"{ip}:{request.url.path}"

        rate_limiter.hit(key, capacity=capacity, refill_seconds=refill_seconds)
        return True

    return _dep
