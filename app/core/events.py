# event bus (emit order updates)
# app/core/events.py
from app.core.realtime import sio


async def emit(room: str, event_type: str, payload: dict) -> None:
    """
    Emit internal event. Current: broadcast via Socket.IO rooms.
    Future: publish via Redis/Postgres.
    """
    await sio.emit(event_type, payload, room=room)
