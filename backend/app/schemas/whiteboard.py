"""Whiteboard sync schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class WhiteboardPointSchema(BaseModel):
    x: float
    y: float


class WhiteboardStrokeSchema(BaseModel):
    stroke_id: str
    color: str = "#FFFFFF"
    width: float = 0.02
    points: list[WhiteboardPointSchema] = Field(default_factory=list)


class WhiteboardStateSchema(BaseModel):
    session_id: str
    strokes: list[WhiteboardStrokeSchema] = Field(default_factory=list)
    updated_at: str | None = None


class WhiteboardUpdateSchema(BaseModel):
    strokes: list[WhiteboardStrokeSchema]
