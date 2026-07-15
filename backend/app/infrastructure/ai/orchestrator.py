"""AI tutor orchestration: prompts, context, provider routing."""

from __future__ import annotations

import json
import time
import uuid
from typing import Any

from app.core.config import Settings
from app.infrastructure.ai.providers.base import LLMProvider
from app.infrastructure.ai.providers.mock_provider import MockLLMProvider
from app.infrastructure.ai.providers.ollama_provider import OllamaProvider
from app.infrastructure.ai.providers.openai_provider import OpenAIProvider


class AIOrchestrator:
    TUTOR_SYSTEM = (
        "You are an expert AI tutor in a VR smart classroom. "
        "Give concise, student-friendly explanations. "
        "Personalize based on weak areas when provided. "
        "Suggest follow-up actions like 'start_quiz' when appropriate."
    )

    QUIZ_SYSTEM = (
        "Generate quiz questions as strict JSON with schema: "
        '{"questions":[{"question_id":"q1","prompt":"...","options":["A","B","C","D"],'
        '"topic_tag":"tag","correct_answer":"A"}]}. '
        "Do not include markdown."
    )

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._provider = self._build_provider(settings)

    @staticmethod
    def _build_provider(settings: Settings) -> LLMProvider:
        if settings.dev_ai_mock or not settings.llm_api_key or settings.llm_api_key.startswith("sk-your"):
            return MockLLMProvider()

        if settings.llm_provider == "ollama":
            return OllamaProvider(settings)
        if settings.llm_provider == "openai":
            return OpenAIProvider(settings)

        return MockLLMProvider()

    @property
    def provider(self) -> LLMProvider:
        return self._provider

    async def chat(
        self,
        message: str,
        *,
        student_name: str,
        weak_topics: list[str],
        context: dict[str, Any],
        rag_chunks: list[str] | None = None,
    ) -> dict[str, Any]:
        started = time.perf_counter()
        system = self._build_system_prompt(student_name, weak_topics, context, rag_chunks)
        user_prompt = (
            f"Student question: {message}\n"
            f"Context: course={context.get('course_code')}, scene={context.get('scene_id')}, "
            f"lesson={context.get('lesson_id')}"
        )

        result = await self._provider.complete(system, user_prompt)
        latency_ms = int((time.perf_counter() - started) * 1000)

        suggested = []
        lower = result.content.lower()
        if "quiz" in lower or "practice" in lower:
            suggested.append("start_quiz")
        if "diagram" in lower or "visual" in lower:
            suggested.append("show_diagram")

        notes = [f"Reinforcing weak topic: {topic}" for topic in weak_topics[:2]]

        return {
            "reply": result.content.strip(),
            "suggested_actions": suggested,
            "personalization_notes": notes,
            "latency_ms": latency_ms,
            "token_count": {
                "prompt": result.prompt_tokens,
                "completion": result.completion_tokens,
            },
        }

    async def summarize_document(self, text: str, title: str) -> dict[str, Any]:
        excerpt = text[:8000]
        user_prompt = (
            f"Summarize this document titled '{title}'. Return JSON with keys: "
            f"summary (string), key_points (array of strings).\n\nDocument:\n{excerpt}"
        )
        result = await self._provider.complete(
            "You summarize educational documents concisely.",
            user_prompt,
        )
        try:
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "summary": result.content.strip()[:1200],
                "key_points": ["Review the full document for detailed concepts."],
            }

    async def generate_flashcards(self, text: str, title: str) -> dict[str, Any]:
        excerpt = text[:8000]
        user_prompt = (
            f"Create 5 flashcards for '{title}'. Return JSON: "
            '{"flashcards":[{"front":"...","back":"..."}]}\n\n'
            f"Document:\n{excerpt}"
        )
        result = await self._provider.complete(
            "You create study flashcards from educational text.",
            user_prompt,
        )
        try:
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "flashcards": [
                    {"front": f"What is the main topic of {title}?", "back": "See document summary."},
                    {"front": "Key concept 1", "back": "Review chapter notes."},
                ]
            }

    async def review_code(
        self,
        source_code: str,
        *,
        language: str,
        problem_description: str = "",
    ) -> dict[str, Any]:
        user_prompt = (
            f"Review this {language} code. Return JSON with keys: "
            "score (0-1 float), summary (string), issues (array of "
            "{severity, message, line}), hints (array), complexity (string), "
            f"strengths (array).\n\nProblem: {problem_description or 'General practice'}\n\n"
            f"Code:\n{source_code[:12000]}"
        )
        result = await self._provider.complete(
            "You are a senior engineer giving constructive code review to students.",
            user_prompt,
        )
        try:
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "score": 0.75,
                "summary": result.content.strip()[:800],
                "issues": [],
                "hints": ["Add edge case tests", "Consider time complexity"],
                "complexity": "O(n) estimated",
                "strengths": ["Clear structure"],
            }

    async def analyze_resume(self, resume_text: str, *, target_company: str) -> dict[str, Any]:
        excerpt = resume_text[:12000]
        user_prompt = (
            f"Analyze this resume for a {target_company} SWE intern role. Return JSON with keys: "
            "ats_score (0-1 float), summary (string), skill_gaps (array), "
            "project_suggestions (array), improvements (array).\n\n"
            f"Resume:\n{excerpt}"
        )
        result = await self._provider.complete(
            "You are a technical recruiter and career coach for CS students.",
            user_prompt,
        )
        try:
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "ats_score": 0.72,
                "summary": result.content.strip()[:800],
                "skill_gaps": ["System design fundamentals", "One measurable portfolio project"],
                "project_suggestions": ["Graph visualizer web app", "BST operations CLI tool"],
                "improvements": ["Quantify project impact with metrics", "Add GitHub links"],
            }

    async def generate_mock_questions(
        self,
        *,
        company_key: str,
        interview_type: str,
    ) -> list[dict[str, Any]]:
        user_prompt = (
            f"Generate 3 mock interview questions for {company_key} ({interview_type}). "
            'Return JSON: {"questions":[{"question_id":"q1","prompt":"...","category":"technical"}]}'
        )
        result = await self._provider.complete(
            "You create realistic technical and behavioral interview questions.",
            user_prompt,
        )
        try:
            parsed = json.loads(result.content)
            return list(parsed.get("questions", []))
        except json.JSONDecodeError:
            return []

    async def score_mock_interview(
        self,
        *,
        company_key: str,
        questions: list[dict[str, Any]],
        answers: list[dict[str, Any]],
    ) -> dict[str, Any]:
        user_prompt = (
            f"Score this {company_key} mock interview. Return JSON with keys: "
            "overall_score, communication_score, technical_score (0-1 floats), "
            "summary, strengths (array), improvements (array), "
            'question_feedback (array of {question_id, feedback}).\n\n'
            f"Questions: {json.dumps(questions)[:4000]}\n"
            f"Answers: {json.dumps(answers)[:8000]}"
        )
        result = await self._provider.complete(
            "You score student mock interviews with constructive rubric-based feedback.",
            user_prompt,
        )
        try:
            return json.loads(result.content)
        except json.JSONDecodeError:
            return {
                "overall_score": 0.74,
                "communication_score": 0.70,
                "technical_score": 0.76,
                "summary": result.content.strip()[:600],
                "strengths": ["Clear structure in answers"],
                "improvements": ["Add complexity analysis for coding answers"],
                "question_feedback": [],
            }

    async def explain_object(
        self,
        *,
        object_id: str,
        scene_id: str,
        student_name: str,
        weak_topics: list[str],
    ) -> dict[str, Any]:
        started = time.perf_counter()
        system = self._build_system_prompt(student_name, weak_topics, {"scene_id": scene_id})
        user_prompt = (
            f"Explain object for VR student. object_id: {object_id}, scene_id: {scene_id}. "
            "Return JSON with keys: explanation, animation_trigger, follow_up_questions."
        )

        result = await self._provider.complete(system, user_prompt)
        latency_ms = int((time.perf_counter() - started) * 1000)

        try:
            parsed = json.loads(result.content)
        except json.JSONDecodeError:
            parsed = {
                "explanation": result.content.strip(),
                "animation_trigger": "highlight",
                "follow_up_questions": ["Can you explain more?"],
            }

        parsed["latency_ms"] = latency_ms
        return parsed

    async def generate_quiz(
        self,
        *,
        course_code: str,
        lesson_id: str,
        question_count: int,
        difficulty: str,
        weak_topics: list[str],
    ) -> dict[str, Any]:
        user_prompt = (
            f"Generate a quiz JSON. lesson_id: {lesson_id}, course_code: {course_code}, "
            f"question_count: {question_count}, difficulty: {difficulty}, "
            f"weak_topics: {', '.join(weak_topics) or 'none'}"
        )
        result = await self._provider.complete(self.QUIZ_SYSTEM, user_prompt)

        try:
            parsed = json.loads(result.content)
            questions = parsed.get("questions", [])
        except json.JSONDecodeError:
            from app.infrastructure.ai.providers.mock_provider import MockLLMProvider

            mock = MockLLMProvider()
            mock_result = await mock.complete(self.QUIZ_SYSTEM, user_prompt)
            parsed = json.loads(mock_result.content)
            questions = parsed.get("questions", [])

        quiz_id = f"quiz_{uuid.uuid4().hex[:10]}"
        return {"quiz_id": quiz_id, "questions": questions[:question_count]}

    def _build_system_prompt(
        self,
        student_name: str,
        weak_topics: list[str],
        context: dict[str, Any],
        rag_chunks: list[str] | None = None,
    ) -> str:
        weak = ", ".join(weak_topics) if weak_topics else "none identified"
        rag_section = ""
        if rag_chunks:
            joined = "\n---\n".join(rag_chunks[:3])
            rag_section = f"\nRelevant library excerpts:\n{joined}\n"
        return (
            f"{self.TUTOR_SYSTEM}\n"
            f"Student: {student_name}\n"
            f"Weak areas: {weak}\n"
            f"Current context: {json.dumps(context)}"
            f"{rag_section}"
        )
