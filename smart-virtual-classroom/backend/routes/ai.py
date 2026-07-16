"""AI tutor routes — chat (SSE), quiz generation, session notes."""

from __future__ import annotations

import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from models.quiz import ChatRequest, QuizGenerateRequest, SessionNotesRequest
from services.claude_service import claude_service

router = APIRouter()


@router.post("/chat")
async def chat_stream(body: ChatRequest) -> StreamingResponse:
    """Stream tutoring response as Server-Sent Events."""

    async def event_generator():
        try:
            async for chunk in claude_service.stream_chat(
                body.message,
                subject=body.subject,
                history=body.history,
                student_name=body.studentName,
                weak_topics=body.weakTopics,
            ):
                yield f"data: {json.dumps({'text': chunk})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:  # noqa: BLE001
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/quiz")
async def generate_quiz(body: QuizGenerateRequest):
    """Generate a quiz as JSON."""
    return await claude_service.generate_quiz(body)


@router.post("/notes")
async def summarize_notes(body: SessionNotesRequest):
    """Summarize a classroom session into study notes."""
    return await claude_service.summarize_session(body)
