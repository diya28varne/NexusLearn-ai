"""Production security configuration tests."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_dev_auth_bypass():
    with pytest.raises(ValidationError, match="DEV_AUTH_BYPASS"):
        Settings(
            environment="production",
            dev_auth_bypass=True,
            jwt_secret="a" * 32,
            llm_provider="openai",
            dev_ai_mock=False,
            firebase_credentials_path="firebase-credentials.json",
            cors_origins="https://dashboard.example.com",
        )


def test_production_rejects_weak_jwt_secret():
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        Settings(
            environment="production",
            dev_auth_bypass=False,
            jwt_secret="change-me-in-production",
            llm_provider="openai",
            dev_ai_mock=False,
            firebase_credentials_path="firebase-credentials.json",
            cors_origins="https://dashboard.example.com",
        )


def test_development_allows_dev_bypass():
    settings = Settings(environment="development", dev_auth_bypass=True)
    assert settings.dev_auth_bypass is True
