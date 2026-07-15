"""Rule-based adaptive learning engine."""

from __future__ import annotations

from typing import Any

from bson import ObjectId

from app.application.services.twin_service import TwinService, WEAK_TOPIC_THRESHOLD
from app.application.use_cases import NotFoundError
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_knowledge_repository import MongoKnowledgeRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository
from app.schemas.adaptive import (
    AdaptiveFeedbackRequestSchema,
    AdaptiveNextResponseSchema,
    AdaptivePathNodeSchema,
    AdaptivePathResponseSchema,
    AdaptiveRecommendationSchema,
)

MASTERY_COMPLETE_THRESHOLD = 0.85
PREREQ_MASTERY_THRESHOLD = 0.7

STYLE_DELIVERY: dict[str, str] = {
    "visual": "either",
    "auditory": "either",
    "practical": "vr",
    "reading": "web",
    "kinesthetic": "vr",
}


class AdaptiveService:
    def __init__(
        self,
        knowledge_repo: MongoKnowledgeRepository,
        course_repo: MongoCourseRepository,
        twin_service: TwinService,
        twin_repo: MongoTwinRepository,
    ) -> None:
        self._knowledge = knowledge_repo
        self._courses = course_repo
        self._twin_service = twin_service
        self._twins = twin_repo

    async def _resolve_course(self, course_code: str):
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")
        return course

    def _node_mastery(self, node: dict[str, Any], topic_mastery: dict[str, Any]) -> float:
        tags = node.get("topic_tags") or [node.get("title", "")]
        scores = []
        for tag in tags:
            if tag in topic_mastery:
                scores.append(float(topic_mastery[tag].get("score", 0.5)))
        if not scores:
            return 0.5
        return sum(scores) / len(scores)

    def _prerequisites_met(
        self,
        node: dict[str, Any],
        nodes_by_key: dict[str, dict[str, Any]],
        topic_mastery: dict[str, Any],
    ) -> bool:
        for prereq_key in node.get("prerequisites", []):
            prereq = nodes_by_key.get(prereq_key)
            if not prereq:
                continue
            if self._node_mastery(prereq, topic_mastery) < PREREQ_MASTERY_THRESHOLD:
                return False
        return True

    def _infer_learning_style(self, twin_doc: dict[str, Any]) -> str:
        signals = twin_doc.get("inferred_signals", {})
        weights: dict[str, float] = {
            "visual": 0.5,
            "auditory": 0.5,
            "practical": 0.5,
            "reading": 0.5,
            "kinesthetic": 0.5,
        }
        if signals.get("prefers_voice"):
            weights["auditory"] += 0.35
        if float(signals.get("avg_session_minutes", 0)) >= 30:
            weights["practical"] += 0.25
            weights["kinesthetic"] += 0.2
        current = twin_doc.get("dimensions", {}).get("learning_style")
        if current in weights:
            weights[current] += 0.15
        return max(weights, key=weights.get)

    async def _ensure_style(self, user_id: str, course_id: ObjectId, twin_doc: dict[str, Any]) -> str:
        style = self._infer_learning_style(twin_doc)
        dimensions = twin_doc.setdefault("dimensions", {})
        if dimensions.get("learning_style") != style:
            dimensions["learning_style"] = style
            await self._twins.save_twin(twin_doc)
        return style

    def _style_match(self, node: dict[str, Any], learning_style: str) -> float:
        affinity = node.get("style_affinity", {})
        return float(affinity.get(learning_style, 0.75))

    def _score_node(
        self,
        node: dict[str, Any],
        mastery: float,
        learning_style: str,
        weak_topics: set[str],
        minutes_available: int,
    ) -> float:
        if node.get("activity_type") == "revision":
            tags = set(node.get("topic_tags", []))
            if not tags.intersection(weak_topics):
                return 0.0

        if mastery > MASTERY_COMPLETE_THRESHOLD and node.get("activity_type") != "revision":
            return 0.0

        if int(node.get("estimated_minutes", 30)) > minutes_available:
            return 0.0

        urgency = 2.0 if set(node.get("topic_tags", [])).intersection(weak_topics) else 1.0
        if mastery < WEAK_TOPIC_THRESHOLD:
            urgency *= 1.3

        forgetting_pressure = 1.5 if mastery < WEAK_TOPIC_THRESHOLD else 1.0
        style_match = self._style_match(node, learning_style)

        return (1.0 - mastery) * urgency * style_match * forgetting_pressure

    def _to_recommendation(
        self,
        node: dict[str, Any],
        mastery: float,
        learning_style: str,
        score: float,
    ) -> AdaptiveRecommendationSchema:
        activity = node.get("activity_type", "lesson")
        if mastery < WEAK_TOPIC_THRESHOLD and activity == "lesson":
            activity = "revision"

        priority = "critical" if mastery < 0.4 else "recommended" if score > 0.8 else "optional"

        if mastery < WEAK_TOPIC_THRESHOLD:
            reason = f"Mastery at {int(mastery * 100)}% — focused remediation recommended"
        elif mastery >= MASTERY_COMPLETE_THRESHOLD:
            reason = "You've mastered this — accelerating to next topic"
        else:
            reason = f"Best fit for your {learning_style} learning style"

        delivery = node.get("delivery_mode", STYLE_DELIVERY.get(learning_style, "either"))

        return AdaptiveRecommendationSchema(
            activity_type=activity,
            resource_id=node.get("resource_id", node["node_key"]),
            title=node.get("title", node["node_key"]),
            reason=reason,
            priority=priority,
            estimated_minutes=int(node.get("estimated_minutes", 30)),
            delivery_mode=delivery,
            scene_id=node.get("scene_id"),
            node_key=node["node_key"],
        )

    async def get_next(
        self,
        user_id: str,
        course_code: str,
        minutes_available: int = 60,
    ) -> AdaptiveNextResponseSchema:
        course = await self._resolve_course(course_code)
        course_id = ObjectId(course.id)

        twin_schema = await self._twin_service.get_twin(user_id, course.code)
        twin_doc = await self._twins.get_by_user_course(user_id, course_id)
        if not twin_doc:
            twin_doc = await self._twins.ensure_twin(user_id, course_id)

        learning_style = await self._ensure_style(user_id, course_id, twin_doc)
        topic_mastery_raw = twin_doc.get("topic_mastery", {})
        weak_topics = set(twin_schema.weak_topics)

        nodes = await self._knowledge.list_nodes_for_course(course_id)
        if not nodes:
            raise NotFoundError(f"No knowledge graph for course {course.code}")

        nodes_by_key = {n["node_key"]: n for n in nodes}
        scored: list[tuple[float, dict[str, Any], float]] = []

        for node in nodes:
            if not self._prerequisites_met(node, nodes_by_key, topic_mastery_raw):
                continue
            mastery = self._node_mastery(node, topic_mastery_raw)
            score = self._score_node(node, mastery, learning_style, weak_topics, minutes_available)
            if score > 0:
                scored.append((score, node, mastery))

        scored.sort(key=lambda x: x[0], reverse=True)

        if not scored:
            fallback = nodes[0]
            mastery = self._node_mastery(fallback, topic_mastery_raw)
            primary = self._to_recommendation(fallback, mastery, learning_style, 0.5)
            return AdaptiveNextResponseSchema(
                course_code=course.code,
                learning_style=learning_style,
                primary=primary,
                alternates=[],
            )

        primary_score, primary_node, primary_mastery = scored[0]
        primary = self._to_recommendation(primary_node, primary_mastery, learning_style, primary_score)

        alternates = [
            self._to_recommendation(node, mastery, learning_style, score)
            for score, node, mastery in scored[1:3]
        ]

        return AdaptiveNextResponseSchema(
            course_code=course.code,
            learning_style=learning_style,
            primary=primary,
            alternates=alternates,
        )

    async def get_path(self, user_id: str, course_code: str) -> AdaptivePathResponseSchema:
        course = await self._resolve_course(course_code)
        course_id = ObjectId(course.id)
        twin_doc = await self._twins.ensure_twin(user_id, course_id)
        topic_mastery = twin_doc.get("topic_mastery", {})
        weak_topics = set(
            t for t, v in topic_mastery.items() if float(v.get("score", 0.5)) < WEAK_TOPIC_THRESHOLD
        )

        nodes = await self._knowledge.list_nodes_for_course(course_id)
        nodes_by_key = {n["node_key"]: n for n in nodes}

        path_nodes: list[AdaptivePathNodeSchema] = []
        for node in nodes:
            mastery = self._node_mastery(node, topic_mastery)
            tags = set(node.get("topic_tags", []))

            if mastery >= MASTERY_COMPLETE_THRESHOLD:
                status = "completed"
            elif tags.intersection(weak_topics):
                status = "revision_due"
            elif self._prerequisites_met(node, nodes_by_key, topic_mastery):
                status = "available"
            else:
                status = "locked"

            path_nodes.append(
                AdaptivePathNodeSchema(
                    node_key=node["node_key"],
                    title=node.get("title", node["node_key"]),
                    activity_type=node.get("activity_type", "lesson"),
                    mastery=round(mastery, 3),
                    status=status,
                    prerequisites=list(node.get("prerequisites", [])),
                )
            )

        return AdaptivePathResponseSchema(course_code=course.code, nodes=path_nodes)

    async def record_feedback(
        self,
        user_id: str,
        course_code: str,
        payload: AdaptiveFeedbackRequestSchema,
    ) -> dict[str, str]:
        course = await self._resolve_course(course_code)
        await self._knowledge.save_feedback(
            user_id=user_id,
            course_id=ObjectId(course.id),
            node_key=payload.node_key,
            resource_id=payload.resource_id,
            accepted=payload.accepted,
        )
        return {"status": "recorded"}
