"""Deterministic AI responses for local development without API keys."""

from __future__ import annotations

import json
import re

from app.infrastructure.ai.providers.base import LLMProvider, LLMResponse


class MockLLMProvider(LLMProvider):
    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def model_name(self) -> str:
        return "mock-tutor-v1"

    async def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        lower = user_prompt.lower()

        if "generate a quiz" in lower or "quiz json" in lower:
            content = _mock_quiz_json(user_prompt)
        elif "summarize this document" in lower:
            content = _mock_summary_json(user_prompt)
        elif "create 5 flashcards" in lower or "flashcards" in lower and "json" in lower:
            content = _mock_flashcards_json(user_prompt)
        elif "review this" in lower and "code" in lower:
            content = _mock_code_review_json(user_prompt)
        elif "analyze this resume" in lower:
            content = _mock_resume_analysis_json(user_prompt)
        elif "generate 3 mock interview" in lower or "mock interview questions" in lower:
            content = _mock_interview_questions_json(user_prompt)
        elif "score this" in lower and "mock interview" in lower:
            content = _mock_interview_score_json(user_prompt)
        elif "explain object" in lower or "object_id" in lower:
            content = _mock_object_explanation(user_prompt)
        else:
            content = _mock_chat_reply(user_prompt, system_prompt)

        return LLMResponse(content=content, prompt_tokens=120, completion_tokens=80)


def _mock_chat_reply(user_prompt: str, system_prompt: str) -> str:
    topic_hint = ""
    if "weak areas" in system_prompt.lower():
        topic_hint = " I'll focus on your weak areas from past quizzes."

    if "binary search" in user_prompt.lower() or "bst" in user_prompt.lower():
        return (
            "A binary search tree (BST) keeps keys in sorted order: left subtree values are smaller, "
            "right subtree values are larger. Search, insert, and delete run in O(log n) time on average."
            f"{topic_hint} Would you like a quick quiz on tree traversal?"
        )
    if "hello" in user_prompt.lower() or "hi" in user_prompt.lower():
        return f"Hello! I'm your AI tutor.{topic_hint} Ask me about your current lesson or request a quiz."

    return (
        f"Great question about '{user_prompt[:80]}'. "
        f"In this lesson, the key idea is to connect the concept to real examples and practice."
        f"{topic_hint} Try asking for a diagram or say 'start quiz' when you're ready."
    )


def _mock_object_explanation(user_prompt: str) -> str:
    object_id = "this object"
    match = re.search(r"object_id[:\s]+([\w_]+)", user_prompt, re.I)
    if match:
        object_id = match.group(1)

    return json.dumps(
        {
            "explanation": (
                f"The 3D model '{object_id}' represents a core learning artifact in this scene. "
                "Interact with it to explore labels, animations, and related theory."
            ),
            "animation_trigger": "highlight",
            "follow_up_questions": [
                "What is the main function of this component?",
                "How does it relate to the current lesson?",
            ],
        }
    )


def _mock_quiz_json(user_prompt: str) -> str:
    lesson = "week_1_intro"
    match = re.search(r"lesson_id[:\s]+([\w_]+)", user_prompt, re.I)
    if match:
        lesson = match.group(1)

    questions = [
        {
            "question_id": "q1",
            "prompt": "What is the average time complexity of BST search?",
            "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
            "topic_tag": "complexity_analysis",
            "correct_answer": "O(log n)",
        },
        {
            "question_id": "q2",
            "prompt": "Which traversal visits the root node between subtrees?",
            "options": ["Inorder", "Preorder", "Postorder", "Level-order"],
            "topic_tag": "tree_traversal",
            "correct_answer": "Inorder",
        },
        {
            "question_id": "q3",
            "prompt": "What property must hold for every node in a BST?",
            "options": [
                "Left keys smaller, right keys larger",
                "All nodes have two children",
                "Tree is perfectly balanced",
                "Keys are stored in array order",
            ],
            "topic_tag": "bst_properties",
            "correct_answer": "Left keys smaller, right keys larger",
        },
    ]
    return json.dumps({"lesson_id": lesson, "questions": questions})


def _mock_summary_json(user_prompt: str) -> str:
    return json.dumps(
        {
            "summary": (
                "This document covers core data structures and algorithms including trees, "
                "graph traversal, and complexity analysis."
            ),
            "key_points": [
                "Binary search trees maintain sorted order",
                "BFS explores level by level; DFS goes deep first",
                "Time complexity guides algorithm selection",
            ],
        }
    )


def _mock_flashcards_json(user_prompt: str) -> str:
    return json.dumps(
        {
            "flashcards": [
                {"front": "What is a BST?", "back": "A tree where left < root < right"},
                {"front": "BFS vs DFS?", "back": "BFS uses a queue; DFS uses a stack/recursion"},
                {"front": "Average BST search?", "back": "O(log n)"},
                {"front": "Graph traversal use case?", "back": "Finding shortest paths or connected components"},
                {"front": "Recursion base case?", "back": "The condition that stops recursive calls"},
            ]
        }
    )


def _mock_code_review_json(user_prompt: str) -> str:
    return json.dumps(
        {
            "score": 0.78,
            "summary": "Solid approach with room to improve edge-case handling and naming clarity.",
            "issues": [
                {"severity": "warning", "message": "Consider empty input handling", "line": 1},
                {"severity": "info", "message": "Add docstring for the main function", "line": 1},
            ],
            "hints": [
                "Walk through a small example by hand",
                "What happens for n=0 or n=1?",
            ],
            "complexity": "O(n) time, O(1) extra space",
            "strengths": ["Correct logic flow", "Readable variable names"],
        }
    )


def _mock_resume_analysis_json(user_prompt: str) -> str:
    company = "google"
    match = re.search(r"for a (\w+)", user_prompt, re.I)
    if match:
        company = match.group(1).lower()

    return json.dumps(
        {
            "ats_score": 0.74,
            "summary": (
                f"Resume shows solid CS fundamentals with room to strengthen DSA depth for {company.title()}."
            ),
            "skill_gaps": [
                "Advanced graph algorithms",
                "System design basics",
                "Quantified project outcomes",
            ],
            "project_suggestions": [
                "Build a pathfinding visualizer using BFS/DFS",
                "Implement a mini search engine with inverted index",
            ],
            "improvements": [
                "Add metrics to bullet points (latency, users, test coverage)",
                "Highlight open-source contributions",
            ],
        }
    )


def _mock_interview_questions_json(user_prompt: str) -> str:
    return json.dumps(
        {
            "questions": [
                {
                    "question_id": "q1",
                    "prompt": "Explain BFS vs DFS and when you would choose each for graph problems.",
                    "category": "technical",
                },
                {
                    "question_id": "q2",
                    "prompt": "How would you implement iterative inorder traversal of a BST?",
                    "category": "technical",
                },
                {
                    "question_id": "q3",
                    "prompt": "Describe a time you collaborated on a difficult team project.",
                    "category": "behavioral",
                },
            ]
        }
    )


def _mock_interview_score_json(user_prompt: str) -> str:
    return json.dumps(
        {
            "overall_score": 0.76,
            "communication_score": 0.72,
            "technical_score": 0.79,
            "summary": "Good fundamentals with clear explanations; deepen complexity analysis on coding answers.",
            "strengths": [
                "Structured STAR responses",
                "Correct graph traversal intuition",
            ],
            "improvements": [
                "State time/space complexity proactively",
                "Use more concrete examples from projects",
            ],
            "question_feedback": [
                {"question_id": "q1", "feedback": "Strong BFS/DFS comparison; mention cycle detection use case."},
                {"question_id": "q2", "feedback": "Correct approach; discuss stack vs Morris traversal tradeoffs."},
                {"question_id": "q3", "feedback": "Good teamwork story; quantify your individual impact."},
            ],
        }
    )
