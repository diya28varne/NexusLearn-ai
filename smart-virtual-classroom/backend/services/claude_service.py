"""Claude AI tutor service with streaming and mock fallback."""

from __future__ import annotations

import json
import os
import uuid
from collections.abc import AsyncIterator
from typing import Any

from models.quiz import ChatMessage, QuizGenerateRequest, QuizQuestion, QuizResponse, SessionNotesRequest

TUTOR_SYSTEM_PROMPT = (
    "You are an expert AI tutor in a VR smart classroom called Smart Virtual Classroom. "
    "Give concise, student-friendly explanations suitable for university-level CS students. "
    "Personalize based on weak areas when provided. "
    "Use clear examples and step-by-step reasoning for algorithms and data structures. "
    "Suggest follow-up actions like 'start_quiz' or 'show_diagram' when appropriate. "
    "Keep responses focused and under 300 words unless the student asks for depth."
)

QUIZ_SYSTEM_PROMPT = (
    "Generate quiz questions as strict JSON with this schema: "
    '{"questions":[{"question":"...","options":["A","B","C","D"],"correct":0,"explanation":"..."}]}. '
    "The 'correct' field is the zero-based index of the correct option. "
    "Do not include markdown or extra text outside the JSON object."
)

NOTES_SYSTEM_PROMPT = (
    "Summarize the classroom session into structured study notes. "
    "Return markdown with sections: Key Concepts, Important Definitions, Examples, "
    "Common Mistakes, and Suggested Review Topics. Keep it concise but complete."
)


class ClaudeService:
    def __init__(self) -> None:
        self.api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        self._client: Any | None = None

    @property
    def is_available(self) -> bool:
        return bool(self.api_key)

    def _get_client(self) -> Any:
        if self._client is None:
            from anthropic import Anthropic

            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def _build_system_prompt(
        self,
        subject: str,
        student_name: str,
        weak_topics: list[str],
    ) -> str:
        weak = ", ".join(weak_topics) if weak_topics else "none identified"
        return (
            f"{TUTOR_SYSTEM_PROMPT}\n\n"
            f"Current subject: {subject}\n"
            f"Student name: {student_name}\n"
            f"Weak areas to reinforce: {weak}"
        )

    async def stream_chat(
        self,
        message: str,
        *,
        subject: str = "Data Structures",
        history: list[ChatMessage] | None = None,
        student_name: str = "Student",
        weak_topics: list[str] | None = None,
    ) -> AsyncIterator[str]:
        if not self.is_available:
            async for chunk in self._mock_stream(message, subject):
                yield chunk
            return

        system = self._build_system_prompt(subject, student_name, weak_topics or [])
        messages = [{"role": m.role, "content": m.content} for m in (history or [])]
        messages.append({"role": "user", "content": message})

        client = self._get_client()
        with client.messages.stream(
            model=self.model,
            max_tokens=1024,
            system=system,
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                if text:
                    yield text

    async def _mock_stream(self, message: str, subject: str) -> AsyncIterator[str]:
        lower = message.lower()
        if "quiz" in lower:
            reply = (
                f"Great idea! I can generate a practice quiz on {subject}. "
                "Use the Quiz panel or ask me to focus on a specific topic like trees or sorting."
            )
        elif "hello" in lower or "hi" in lower:
            reply = (
                f"Hello! I'm your AI tutor for {subject}. "
                "Ask me to explain concepts, walk through algorithms, or request a quiz."
            )
        else:
            reply = (
                f"Here's a helpful explanation about your question on {subject}: "
                f"'{message[:120]}'. "
                "In a full session I'd break this down step-by-step with examples. "
                "Try adding your ANTHROPIC_API_KEY for live Claude tutoring."
            )

        for word in reply.split(" "):
            yield word + " "

    async def generate_quiz(self, request: QuizGenerateRequest) -> QuizResponse:
        if not self.is_available:
            return self._mock_quiz(request)

        prompt = (
            f"Subject: {request.subject}\n"
            f"Topic: {request.topic}\n"
            f"Difficulty: {request.difficulty}\n"
            f"Question count: {request.questionCount}"
        )
        client = self._get_client()
        response = client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=QUIZ_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text if response.content else "{}"
        return self._parse_quiz_response(raw, request)

    def _parse_quiz_response(self, raw: str, request: QuizGenerateRequest) -> QuizResponse:
        try:
            cleaned = raw.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[-1]
                cleaned = cleaned.rsplit("```", 1)[0]
            data = json.loads(cleaned)
            questions = [
                QuizQuestion(
                    question=q["question"],
                    options=q["options"],
                    correct=int(q["correct"]),
                    explanation=q.get("explanation", ""),
                )
                for q in data.get("questions", [])
            ]
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            return self._mock_quiz(request)

        if not questions:
            return self._mock_quiz(request)

        return QuizResponse(
            quizId=f"quiz_{uuid.uuid4().hex[:12]}",
            subject=request.subject,
            topic=request.topic,
            questions=questions[: request.questionCount],
        )

    def _mock_quiz(self, request: QuizGenerateRequest) -> QuizResponse:
        base_questions = [
            QuizQuestion(
                question="What is the average time complexity of binary search?",
                options=["O(1)", "O(log n)", "O(n)", "O(n log n)"],
                correct=1,
                explanation="Binary search halves the search space each step.",
            ),
            QuizQuestion(
                question="Which structure uses FIFO ordering?",
                options=["Stack", "Queue", "Tree", "Graph"],
                correct=1,
                explanation="Queues process First-In-First-Out.",
            ),
            QuizQuestion(
                question="What does OOP stand for?",
                options=[
                    "Object-Oriented Programming",
                    "Open Output Protocol",
                    "Ordered Operation Process",
                    "Optimal Object Path",
                ],
                correct=0,
                explanation="OOP is Object-Oriented Programming.",
            ),
            QuizQuestion(
                question="Which layer is responsible for routing in the OSI model?",
                options=["Data Link", "Network", "Transport", "Session"],
                correct=1,
                explanation="Layer 3 (Network) handles routing.",
            ),
            QuizQuestion(
                question="Which SQL command retrieves rows from a table?",
                options=["INSERT", "UPDATE", "SELECT", "DELETE"],
                correct=2,
                explanation="SELECT reads data from tables.",
            ),
        ]
        return QuizResponse(
            quizId=f"quiz_{uuid.uuid4().hex[:12]}",
            subject=request.subject,
            topic=request.topic,
            questions=base_questions[: request.questionCount],
        )

    async def summarize_session(self, request: SessionNotesRequest) -> dict[str, str]:
        transcript_text = "\n".join(
            f"{m.role.upper()}: {m.content}" for m in request.transcript
        )
        if not self.is_available:
            return {
                "notes": (
                    f"# {request.subject} — Session Notes\n\n"
                    "## Key Concepts\n"
                    "- Reviewed core topics from the live session.\n\n"
                    "## Summary\n"
                    f"{request.sessionSummary or 'Practice problems and Q&A covered in class.'}\n\n"
                    "## Suggested Review\n"
                    "- Revisit weak topics and attempt a practice quiz."
                )
            }

        client = self._get_client()
        user_content = (
            f"Subject: {request.subject}\n\n"
            f"Session summary hint: {request.sessionSummary or 'N/A'}\n\n"
            f"Transcript:\n{transcript_text or 'No transcript provided.'}"
        )
        response = client.messages.create(
            model=self.model,
            max_tokens=1500,
            system=NOTES_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )
        notes = response.content[0].text if response.content else "No notes generated."
        return {"notes": notes}


claude_service = ClaudeService()
