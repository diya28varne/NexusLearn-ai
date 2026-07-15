"""Firebase Admin SDK initialization and ID token verification."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import firebase_admin
from firebase_admin import auth, credentials

from app.core.config import Settings
from app.core.security import create_dev_firebase_token_payload

logger = logging.getLogger(__name__)

_firebase_initialized = False


def init_firebase(settings: Settings) -> None:
    """Initialize Firebase Admin SDK when credentials are available."""
    global _firebase_initialized

    if _firebase_initialized or firebase_admin._apps:
        _firebase_initialized = True
        return

    cred_path = Path(settings.firebase_credentials_path)
    if not cred_path.is_file():
        logger.warning(
            "Firebase credentials not found at %s. Using dev auth bypass if enabled.",
            cred_path,
        )
        return

    cred = credentials.Certificate(str(cred_path))
    firebase_admin.initialize_app(cred, {"projectId": settings.firebase_project_id})
    _firebase_initialized = True
    logger.info("Firebase Admin SDK initialized for project %s", settings.firebase_project_id)


def verify_firebase_token(id_token: str, settings: Settings) -> dict[str, Any]:
    """
    Verify a Firebase ID token and return decoded claims.

    In development, when credentials are missing or dev_auth_bypass is enabled,
    accepts the literal token `dev-token` and returns a mock user payload.
    """
    if settings.dev_auth_bypass or not Path(settings.firebase_credentials_path).is_file():
        if settings.environment == "production":
            raise PermissionError("Firebase authentication is not configured for production")

        if id_token == "dev-token":
            return create_dev_firebase_token_payload()

        # Allow passing uid:email:name for flexible local testing
        if id_token.startswith("dev:"):
            parts = id_token.split(":", 3)
            uid = parts[1] if len(parts) > 1 else "dev-user-001"
            email = parts[2] if len(parts) > 2 else f"{uid}@virtualcampus.ai"
            name = parts[3] if len(parts) > 3 else "Dev Student"
            return create_dev_firebase_token_payload(uid=uid, email=email, name=name)

    if not firebase_admin._apps:
        init_firebase(settings)

    if not firebase_admin._apps:
        raise PermissionError("Firebase is not initialized")

    decoded = auth.verify_id_token(id_token)
    return decoded
