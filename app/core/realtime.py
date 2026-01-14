# Socket.IO realtime server and events.
from __future__ import annotations

from typing import Any

import socketio
from fastapi import FastAPI

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins="*",
)


def create_socketio_app(fastapi_app: FastAPI) -> socketio.ASGIApp:
    return socketio.ASGIApp(sio, other_asgi_app=fastapi_app)


@sio.event
async def connect(sid: str, environ: dict, auth: Any | None = None) -> None:
    print("Client connected:", sid)


@sio.event
async def disconnect(sid: str) -> None:
    print("Client disconnected:", sid)


@sio.event
async def join(sid: str, data: Any) -> None:
    if isinstance(data, dict):
        room = data.get("room")
    else:
        room = data
    if not room:
        return
    sio.enter_room(sid, room)
    await sio.emit("joined", {"room": room}, to=sid)


@sio.event
async def order_created(sid: str, data: dict) -> None:
    await sio.emit("order:new", data, room="kitchen:1")
