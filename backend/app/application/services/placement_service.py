"""Company placement readiness scoring from twin + career signals."""

from __future__ import annotations

from typing import Any


class PlacementReadinessEngine:
    @staticmethod
    def _knowledge_score(topic_mastery: dict[str, Any]) -> float:
        if not topic_mastery:
            return 0.5
        scores = [float(v.get("score", 0.5)) for v in topic_mastery.values()]
        return round(sum(scores) / len(scores), 3)

    @staticmethod
    def compute_signals(
        twin: dict[str, Any],
        *,
        resume_score: float | None,
        mock_score: float | None,
        focus_topics: list[str],
    ) -> dict[str, float]:
        topic_mastery: dict[str, Any] = twin.get("topic_mastery", {})
        dimensions: dict[str, Any] = twin.get("dimensions", {})

        topic_scores = [
            float(topic_mastery.get(topic, {}).get("score", 0.5)) for topic in focus_topics
        ]
        dsa_topics = sum(topic_scores) / len(topic_scores) if topic_scores else 0.5
        coding = float(dimensions.get("coding_ability", 0.5))
        dsa = round(dsa_topics * 0.65 + coding * 0.35, 3)

        knowledge = PlacementReadinessEngine._knowledge_score(topic_mastery)
        projects = round(min(1.0, coding * 0.5 + knowledge * 0.35 + 0.15), 3)

        return {
            "dsa": dsa,
            "projects": projects,
            "resume": resume_score if resume_score is not None else 0.5,
            "communication": float(dimensions.get("communication_skills", 0.5)),
            "core": knowledge,
            "mock_interview": mock_score
            if mock_score is not None
            else float(dimensions.get("interview_readiness", 0.5)),
        }

    @staticmethod
    def compute_readiness(
        signals: dict[str, float],
        rubric: dict[str, float],
    ) -> tuple[float, list[str], list[str]]:
        percent = round(sum(signals[key] * weight for key, weight in rubric.items()) * 100, 1)
        gaps: list[str] = []
        recommendations: list[str] = []

        ordered = sorted(signals.items(), key=lambda item: item[1])
        for key, value in ordered[:3]:
            if value < 0.55:
                label = key.replace("_", " ")
                gaps.append(f"{label.title()} at {int(value * 100)}%")
                if key == "dsa":
                    recommendations.append("Complete adaptive DSA drills on weak graph/tree topics")
                elif key == "communication":
                    recommendations.append("Practice mock behavioral answers with STAR format")
                elif key == "mock_interview":
                    recommendations.append("Schedule a company-specific mock interview this week")
                elif key == "resume":
                    recommendations.append("Run resume analysis and address listed skill gaps")
                elif key == "projects":
                    recommendations.append("Add one portfolio project demonstrating CS301 concepts")
                else:
                    recommendations.append(f"Review core lessons to raise {label}")

        if not recommendations:
            recommendations.append("Maintain momentum with weekly mock interviews and coding practice")

        return percent, gaps, recommendations
