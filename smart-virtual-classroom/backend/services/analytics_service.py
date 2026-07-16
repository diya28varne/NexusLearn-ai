"""MongoDB analytics service with demo seed data."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from db import get_collection
from models.student import (
    ActivityLogRequest,
    DailyActivity,
    QuizHistoryItem,
    Recommendation,
    SkillScores,
    StudentAnalytics,
)


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _demo_analytics(student_id: str) -> dict[str, Any]:
    today = datetime.now(UTC).date()
    weekly = [
        DailyActivity(
            date=(today - timedelta(days=6 - i)).isoformat(),
            minutesStudied=[25, 40, 35, 50, 30, 45, 55][i],
            questionsAsked=[3, 5, 4, 7, 2, 6, 8][i],
        )
        for i in range(7)
    ]
    return {
        "studentId": student_id,
        "skillScores": SkillScores(
            dsa=78,
            algorithms=72,
            oop=85,
            networks=68,
            os=74,
            dbms=80,
        ).model_dump(),
        "classAverage": SkillScores(
            dsa=70,
            algorithms=68,
            oop=75,
            networks=65,
            os=70,
            dbms=72,
        ).model_dump(),
        "weeklyActivity": [a.model_dump() for a in weekly],
        "quizHistory": [
            QuizHistoryItem(
                id="quiz_demo_1",
                subject="Data Structures",
                topic="Binary Trees",
                score=85,
                totalQuestions=10,
                timeTaken=420,
                takenAt=(today - timedelta(days=2)).isoformat(),
                trend="up",
            ).model_dump(),
            QuizHistoryItem(
                id="quiz_demo_2",
                subject="Algorithms",
                topic="Sorting",
                score=70,
                totalQuestions=10,
                timeTaken=510,
                takenAt=(today - timedelta(days=5)).isoformat(),
                trend="same",
            ).model_dump(),
        ],
        "recommendations": [
            Recommendation(topic="Graph Traversal", mastery=55, subject="Algorithms").model_dump(),
            Recommendation(topic="TCP/IP Basics", mastery=62, subject="Networks").model_dump(),
            Recommendation(topic="Normalization", mastery=71, subject="DBMS").model_dump(),
        ],
        "aiTimeline": [
            {"date": (today - timedelta(days=i)).isoformat(), "count": max(1, 8 - i), "label": "AI queries"}
            for i in range(7)
        ][::-1],
        "topicDifficulty": [
            {"topic": "Dynamic Programming", "percent": 72},
            {"topic": "Graph Algorithms", "percent": 65},
            {"topic": "Process Scheduling", "percent": 58},
        ],
        "focusScore": 82.5,
        "updatedAt": _now_iso(),
    }


class AnalyticsService:
    def __init__(self) -> None:
        self.collection = get_collection("student_analytics")
        self.activity_collection = get_collection("activity_logs")

    def _ensure_seed(self, student_id: str) -> dict[str, Any]:
        doc = self.collection.find_one({"studentId": student_id})
        if doc:
            doc.pop("_id", None)
            return doc

        demo = _demo_analytics(student_id)
        self.collection.insert_one(demo.copy())
        return demo

    def get_student_analytics(self, student_id: str) -> StudentAnalytics:
        doc = self._ensure_seed(student_id)
        return StudentAnalytics(
            skillScores=SkillScores(**doc["skillScores"]),
            classAverage=SkillScores(**doc.get("classAverage", {})) if doc.get("classAverage") else None,
            weeklyActivity=[DailyActivity(**a) for a in doc.get("weeklyActivity", [])],
            quizHistory=[QuizHistoryItem(**q) for q in doc.get("quizHistory", [])],
            recommendations=[Recommendation(**r) for r in doc.get("recommendations", [])],
            aiTimeline=doc.get("aiTimeline", []),
            topicDifficulty=doc.get("topicDifficulty", []),
            focusScore=float(doc.get("focusScore", 0)),
        )

    def log_activity(self, payload: ActivityLogRequest) -> dict[str, str]:
        today = datetime.now(UTC).date().isoformat()
        self.activity_collection.insert_one(
            {
                "studentId": payload.studentId,
                "subject": payload.subject,
                "minutesStudied": payload.minutesStudied,
                "questionsAsked": payload.questionsAsked,
                "date": today,
                "loggedAt": _now_iso(),
            }
        )

        doc = self._ensure_seed(payload.studentId)
        weekly = doc.get("weeklyActivity", [])
        updated = False
        for entry in weekly:
            if entry.get("date") == today:
                entry["minutesStudied"] = entry.get("minutesStudied", 0) + payload.minutesStudied
                entry["questionsAsked"] = entry.get("questionsAsked", 0) + payload.questionsAsked
                updated = True
                break

        if not updated:
            weekly.append(
                DailyActivity(
                    date=today,
                    minutesStudied=payload.minutesStudied,
                    questionsAsked=payload.questionsAsked,
                ).model_dump()
            )
            weekly = weekly[-7:]

        self.collection.update_one(
            {"studentId": payload.studentId},
            {"$set": {"weeklyActivity": weekly, "updatedAt": _now_iso()}},
        )
        return {"status": "logged", "date": today}


analytics_service = AnalyticsService()
