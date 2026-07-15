"""Unit tests for security helpers."""

from datetime import UTC, datetime

import pytest

from app.core.config import Settings
from app.core.security import create_session_token, decode_session_token, TokenError


@pytest.fixture
def settings():
    return Settings(jwt_secret="unit-test-secret", session_token_expire_minutes=60)


def test_create_and_decode_session_token(settings):
    token, expires_at = create_session_token(
        session_id="session123",
        user_id="user456",
        course_code="CS301",
        scene_id="tech_lab",
        settings=settings,
    )

    assert isinstance(token, str)
    assert expires_at > datetime.now(UTC)

    payload = decode_session_token(token, settings)
    assert payload["session_id"] == "session123"
    assert payload["sub"] == "user456"
    assert payload["course_code"] == "CS301"
    assert payload["scene_id"] == "tech_lab"


def test_decode_invalid_token_raises(settings):
    with pytest.raises(TokenError):
        decode_session_token("not-a-valid-token", settings)
