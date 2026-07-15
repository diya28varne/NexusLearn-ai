"""Standard API response helpers."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from fastapi import Request

from app.schemas import ApiResponse


def success_response(request: Request, data: Any, status_code: int = 200) -> tuple[dict, int]:
    payload = ApiResponse(
        success=True,
        data=data,
        error=None,
        meta={
            "request_id": getattr(request.state, "request_id", ""),
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )
    return payload.model_dump(), status_code


def error_response(request: Request, message: str, status_code: int) -> tuple[dict, int]:
    payload = ApiResponse(
        success=False,
        data=None,
        error=message,
        meta={
            "request_id": getattr(request.state, "request_id", ""),
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )
    return payload.model_dump(), status_code
