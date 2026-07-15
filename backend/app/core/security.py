"""JWT utilities for Unity session tokens and dev auth helpers."""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from jose import JWTError, jwt

from app.core.config import Settings


class TokenError(Exception):
    """Raised when a token cannot be created or validated."""


def create_session_token(
    *,
    session_id: str,
    user_id: str,
    course_code: str,
    scene_id: str,
    settings: Settings,
) -> tuple[str, datetime]:
    """Create a signed JWT for Unity VR session authentication."""
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.session_token_expire_minutes)
    payload = {
        "sub": user_id,
        "session_id": session_id,
        "course_code": course_code,
        "scene_id": scene_id,
        "type": "session",
        "exp": expires_at,
        "jti": str(uuid4()),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, expires_at


def decode_session_token(token: str, settings: Settings) -> dict[str, Any]:
    """Validate and decode a Unity session JWT."""
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise TokenError("Invalid or expired session token") from exc

    if payload.get("type") != "session":
        raise TokenError("Invalid token type")

    return payload


def create_dev_firebase_token_payload(
    *,
    uid: str = "dev-user-001",
    email: str = "dev.student@virtualcampus.ai",
    name: str = "Dev Student",
) -> dict[str, Any]:
    """Build a mock Firebase token payload for local development."""
    return {
        "uid": uid,
        "email": email,
        "name": name,
        "firebase": {"sign_in_provider": "password"},
    }
