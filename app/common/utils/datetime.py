# app/common/utils/datetime.py
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")

def utc_now() -> datetime:
    """Giờ UTC hiện tại."""
    return datetime.now(timezone.utc)

def vn_now() -> datetime:
    """Giờ Việt Nam hiện tại."""
    return datetime.now(VN_TZ)

def to_iso(dt: datetime) -> str:
    """Serialize datetime -> ISO string."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()

def parse_iso(s: str) -> datetime:
    """Parse ISO string -> datetime (cố gắng giữ tz)."""
    return datetime.fromisoformat(s.replace("Z", "+00:00"))
