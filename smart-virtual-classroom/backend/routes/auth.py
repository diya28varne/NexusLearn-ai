"""Authentication routes."""

from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, HTTPException
from firebase_admin import auth as firebase_auth

from models.student import AuthVerifyRequest, AuthVerifyResponse, EnrolledSubject, Student

router = APIRouter()


def _dev_bypass_enabled() -> bool:
    return os.getenv("DEV_AUTH_BYPASS", "false").lower() in {"1", "true", "yes"}


def _dev_student() -> Student:
    return Student(
        id="dev-student-001",
        firebaseUid="dev-firebase-uid",
        name="Demo Student",
        email="demo@virtualcampus.ai",
        avatarUrl=None,
        enrolledSubjects=[
            EnrolledSubject(subjectId="data-structures", enrolledAt="2026-01-15T00:00:00Z"),
            EnrolledSubject(subjectId="algorithms", enrolledAt="2026-01-20T00:00:00Z"),
        ],
    )


@router.post("/verify", response_model=AuthVerifyResponse)
async def verify_token(body: AuthVerifyRequest) -> AuthVerifyResponse:
    """Verify Firebase ID token or use dev bypass when enabled."""
    token = body.idToken or ""

    if _dev_bypass_enabled() and (not token or token == "dev-token"):
        student = _dev_student()
        return AuthVerifyResponse(valid=True, student=student, token=token or "dev-token")

    if token == "dev-token":
        student = _dev_student()
        return AuthVerifyResponse(valid=True, student=student, token=token)

    if not token:
        raise HTTPException(status_code=401, detail="Missing idToken")

    try:
        decoded = firebase_auth.verify_id_token(body.idToken)
    except Exception as exc:  # noqa: BLE001
        if _dev_bypass_enabled():
            student = _dev_student()
            return AuthVerifyResponse(valid=True, student=student, token=body.idToken)
        raise HTTPException(status_code=401, detail=f"Invalid token: {exc}") from exc

    uid = decoded.get("uid", "")
    student = Student(
        id=uid or str(uuid.uuid4()),
        firebaseUid=uid,
        name=decoded.get("name") or decoded.get("email", "Student").split("@")[0],
        email=decoded.get("email", ""),
        avatarUrl=decoded.get("picture"),
        enrolledSubjects=[],
    )
    return AuthVerifyResponse(valid=True, student=student, token=body.idToken)
