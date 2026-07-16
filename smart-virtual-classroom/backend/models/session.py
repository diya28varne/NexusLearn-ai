from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class LabSessionStart(BaseModel):
    studentId: str
    labType: str
    roomId: str | None = None


class LabSessionEnd(BaseModel):
    sessionId: str
    completionPercent: float = 100.0


class LabActionLog(BaseModel):
    sessionId: str
    action: str
    payload: dict[str, Any] = Field(default_factory=dict)


class LabSessionResponse(BaseModel):
    sessionId: str
    labType: str
    startTime: str
    endTime: str | None = None
    completionPercent: float = 0.0


class WebSocketMessage(BaseModel):
    type: Literal[
        "whiteboard_stroke",
        "qa",
        "raise_hand",
        "presence",
        "ping",
        "pong",
        "error",
    ]
    payload: dict[str, Any] = Field(default_factory=dict)
    sender_id: str | None = None
    timestamp: str | None = None
