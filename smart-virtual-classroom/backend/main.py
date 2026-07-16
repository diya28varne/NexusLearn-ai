"""Smart Virtual Classroom — FastAPI backend."""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from db import close_client, ping_db
from routes import ai, analytics, auth, labs

load_dotenv()


def _init_firebase() -> bool:
    cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH", "").strip()
    if not cred_path or not os.path.isfile(cred_path):
        return False
    try:
        import firebase_admin
        from firebase_admin import credentials

        if not firebase_admin._apps:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        return True
    except Exception:  # noqa: BLE001
        return False


class WebSocketManager:
    """Manages classroom WebSocket rooms for realtime collaboration."""

    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, WebSocket]] = {}
        self.participants: dict[str, dict[str, dict[str, Any]]] = {}

    async def connect(self, room_id: str, student_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, {})[student_id] = websocket
        self.participants.setdefault(room_id, {})[student_id] = {
            "id": student_id,
            "name": f"Student {student_id[:6]}",
            "status": "active",
            "handRaised": False,
        }
        await self.broadcast_presence(room_id)

    def disconnect(self, room_id: str, student_id: str) -> None:
        room = self.rooms.get(room_id, {})
        room.pop(student_id, None)
        if not room:
            self.rooms.pop(room_id, None)

        parts = self.participants.get(room_id, {})
        parts.pop(student_id, None)
        if not parts:
            self.participants.pop(room_id, None)

    async def broadcast(
        self,
        room_id: str,
        message: dict[str, Any],
        *,
        exclude: str | None = None,
    ) -> None:
        room = self.rooms.get(room_id, {})
        payload = json.dumps(message)
        dead: list[str] = []
        for sid, ws in room.items():
            if exclude and sid == exclude:
                continue
            try:
                await ws.send_text(payload)
            except Exception:  # noqa: BLE001
                dead.append(sid)
        for sid in dead:
            self.disconnect(room_id, sid)

    async def broadcast_presence(self, room_id: str) -> None:
        participants = list(self.participants.get(room_id, {}).values())
        await self.broadcast(
            room_id,
            {
                "type": "presence",
                "payload": {"participants": participants, "count": len(participants)},
                "timestamp": datetime.now(UTC).isoformat(),
            },
        )

    async def handle_message(
        self,
        room_id: str,
        student_id: str,
        raw: str,
    ) -> None:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            await self.send_to(room_id, student_id, {"type": "error", "payload": {"message": "Invalid JSON"}})
            return

        msg_type = data.get("type", "")
        payload = data.get("payload", {})
        timestamp = datetime.now(UTC).isoformat()

        if msg_type == "ping":
            await self.send_to(room_id, student_id, {"type": "pong", "payload": {}, "timestamp": timestamp})
            return

        if msg_type == "raise_hand":
            part = self.participants.get(room_id, {}).get(student_id)
            if part:
                part["handRaised"] = bool(payload.get("raised", True))
            await self.broadcast(
                room_id,
                {
                    "type": "raise_hand",
                    "payload": {"studentId": student_id, "raised": part["handRaised"] if part else True},
                    "sender_id": student_id,
                    "timestamp": timestamp,
                },
            )
            await self.broadcast_presence(room_id)
            return

        if msg_type in {"whiteboard_stroke", "qa"}:
            await self.broadcast(
                room_id,
                {
                    "type": msg_type,
                    "payload": payload,
                    "sender_id": student_id,
                    "timestamp": timestamp,
                },
            )
            return

        if msg_type == "presence":
            name = payload.get("name")
            if name and student_id in self.participants.get(room_id, {}):
                self.participants[room_id][student_id]["name"] = name
            await self.broadcast_presence(room_id)
            return

        await self.broadcast(
            room_id,
            {"type": msg_type or "message", "payload": payload, "sender_id": student_id, "timestamp": timestamp},
        )

    async def send_to(self, room_id: str, student_id: str, message: dict[str, Any]) -> None:
        ws = self.rooms.get(room_id, {}).get(student_id)
        if ws:
            await ws.send_text(json.dumps(message))


ws_manager = WebSocketManager()
firebase_initialized = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    global firebase_initialized
    firebase_initialized = _init_firebase()
    yield
    close_client()


app = FastAPI(
    title="Smart Virtual Classroom API",
    version="1.0.0",
    lifespan=lifespan,
)

origins = [
    o.strip()
    for o in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000",
    ).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(labs.router, prefix="/api/labs", tags=["labs"])


@app.get("/health")
async def health():
    db_status = ping_db()
    return {
        "status": "ok",
        "service": "smart-virtual-classroom",
        "firebase": firebase_initialized,
        "mongodb": db_status,
        "devAuthBypass": os.getenv("DEV_AUTH_BYPASS", "false").lower() in {"1", "true", "yes"},
    }


@app.websocket("/ws/{room_id}/{student_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, student_id: str):
    await ws_manager.connect(room_id, student_id, websocket)
    try:
        while True:
            raw = await websocket.receive_text()
            await ws_manager.handle_message(room_id, student_id, raw)
    except WebSocketDisconnect:
        ws_manager.disconnect(room_id, student_id)
        await ws_manager.broadcast_presence(room_id)
