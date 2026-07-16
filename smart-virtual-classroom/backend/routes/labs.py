"""Interactive lab session routes."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException

from db import get_collection
from models.session import LabActionLog, LabSessionEnd, LabSessionResponse, LabSessionStart

router = APIRouter()


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _sessions():
    return get_collection("lab_sessions")


def _actions():
    return get_collection("lab_actions")


@router.post("/session/start", response_model=LabSessionResponse)
async def start_session(body: LabSessionStart) -> LabSessionResponse:
    return await _start_session(body)


@router.post("/session/end", response_model=LabSessionResponse)
async def end_session(body: LabSessionEnd) -> LabSessionResponse:
    return await _end_session(body)


async def _start_session(body: LabSessionStart) -> LabSessionResponse:
    session_id = f"lab_{uuid.uuid4().hex[:12]}"
    doc = {
        "sessionId": session_id,
        "studentId": body.studentId,
        "labType": body.labType,
        "roomId": body.roomId,
        "startTime": _now_iso(),
        "endTime": None,
        "completionPercent": 0.0,
        "status": "active",
    }
    _sessions().insert_one(doc)
    return LabSessionResponse(
        sessionId=session_id,
        labType=body.labType,
        startTime=doc["startTime"],
        completionPercent=0.0,
    )


async def _end_session(body: LabSessionEnd) -> LabSessionResponse:
    result = _sessions().find_one_and_update(
        {"sessionId": body.sessionId},
        {
            "$set": {
                "endTime": _now_iso(),
                "completionPercent": body.completionPercent,
                "status": "completed",
            }
        },
        return_document=True,
    )
    if not result:
        raise HTTPException(status_code=404, detail="Lab session not found")

    return LabSessionResponse(
        sessionId=result["sessionId"],
        labType=result["labType"],
        startTime=result["startTime"],
        endTime=result.get("endTime"),
        completionPercent=float(result.get("completionPercent", 0)),
    )


@router.post("/actions")
async def log_lab_action(body: LabActionLog):
    """Log an action performed during a lab session."""
    session = _sessions().find_one({"sessionId": body.sessionId})
    if not session:
        raise HTTPException(status_code=404, detail="Lab session not found")

    entry = {
        "sessionId": body.sessionId,
        "action": body.action,
        "payload": body.payload,
        "loggedAt": _now_iso(),
    }
    _actions().insert_one(entry)
    return {"status": "logged", "action": body.action}
