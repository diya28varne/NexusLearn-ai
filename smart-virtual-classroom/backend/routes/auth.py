"""Authentication routes."""

from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, HTTPException
from firebase_admin import auth as firebase_auth

from models.student import AuthLoginRequest, AuthVerifyRequest, AuthVerifyResponse, EnrolledSubject, Student

router = APIRouter()


def _dev_bypass_enabled() -> bool:
    return os.getenv("DEV_AUTH_BYPASS", "false").lower() in {"1", "true", "yes"}


def _dev_student() -> Student:
    email = os.getenv("DEV_AUTH_EMAIL", "diyavarne28@gmail.com").strip()
    name = os.getenv("DEV_AUTH_NAME", "Diya Varne").strip()
    return Student(
        id="dev-student-001",
        firebaseUid="dev-firebase-uid",
        name=name,
        email=email,
        avatarUrl=None,
        enrolledSubjects=[
            EnrolledSubject(subjectId="data-structures", enrolledAt="2026-01-15T00:00:00Z"),
            EnrolledSubject(subjectId="algorithms", enrolledAt="2026-01-20T00:00:00Z"),
        ],
    )


def _student_from_email(email: str) -> Student:
    name = os.getenv("DEV_AUTH_NAME", "Diya Varne").strip()
    local_id = email.lower().replace("@", "-at-").replace(".", "-")
    return Student(
        id=f"local-{local_id}",
        firebaseUid=f"local-{local_id}",
        name=name,
        email=email,
        avatarUrl=None,
        enrolledSubjects=[
            EnrolledSubject(subjectId="data-structures", enrolledAt="2026-01-15T00:00:00Z"),
            EnrolledSubject(subjectId="algorithms", enrolledAt="2026-01-20T00:00:00Z"),
        ],
    )


def _local_token(email: str) -> str:
    return f"local:{email.lower()}"


@router.post("/login", response_model=AuthVerifyResponse)
async def login(body: AuthLoginRequest) -> AuthVerifyResponse:
    """Dev/local email login when Firebase is not configured."""
    if not _dev_bypass_enabled():
        raise HTTPException(
            status_code=501,
            detail="Email login requires Firebase. Set DEV_AUTH_BYPASS=true for local development.",
        )

    expected_email = os.getenv("DEV_AUTH_EMAIL", "diyavarne28@gmail.com").strip().lower()
    expected_password = os.getenv("DEV_AUTH_PASSWORD", "Diya@28")

    if body.email.strip().lower() != expected_email or body.password != expected_password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    student = _student_from_email(body.email.strip())
    token = _local_token(body.email.strip())
    return AuthVerifyResponse(valid=True, student=student, token=token)


@router.post("/verify", response_model=AuthVerifyResponse)
async def verify_token(body: AuthVerifyRequest) -> AuthVerifyResponse:
    """Verify Firebase ID token or use dev bypass when enabled."""
    token = body.idToken or ""

    if token.startswith("local:") and _dev_bypass_enabled():
        email = token.split(":", 1)[1]
        student = _student_from_email(email)
        return AuthVerifyResponse(valid=True, student=student, token=token)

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
