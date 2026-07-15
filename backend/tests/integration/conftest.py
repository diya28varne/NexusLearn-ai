"""Integration test fixtures with seeded course data."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from bson import ObjectId

import app.infrastructure.database.mongodb as mongodb_module
from app.infrastructure.seed.knowledge_graph import CS301_KNOWLEDGE_NODES
from app.infrastructure.seed.placement_templates import PLACEMENT_COMPANY_TEMPLATES
from app.infrastructure.vectors import get_vector_store
from app.core.config import get_settings
from app.infrastructure.library.chunker import chunk_text
from app.infrastructure.library.embedder import Embedder
from app.infrastructure.vectors.memory_vector_store import VectorRecord


@pytest.fixture(autouse=True)
async def seed_courses(client):
    db = mongodb_module.get_database()
    await db.courses.delete_many({})
    await db.users.delete_many({})
    await db.sessions.delete_many({})
    await db.interactive_objects.delete_many({})
    await db.knowledge_nodes.delete_many({})
    await db.library_documents.delete_many({})
    await db.code_submissions.delete_many({})
    await db.digital_twins.delete_many({})
    await db.placement_company_templates.delete_many({})
    await db.placement_readiness.delete_many({})
    await db.mock_interviews.delete_many({})
    await db.resume_analyses.delete_many({})

    now = datetime.now(UTC)
    cs301_id = ObjectId()
    await db.courses.insert_many(
        [
            {
                "_id": cs301_id,
                "code": "CS301",
                "title": "Data Structures & Algorithms",
                "description": "Core CS course",
                "instructor_id": None,
                "scenes": [
                    {
                        "scene_id": "main_tower",
                        "display_name": "Main Tower",
                        "unity_scene_name": "MainTower",
                        "max_capacity": 50,
                    },
                    {
                        "scene_id": "tech_lab",
                        "display_name": "Tech Lab",
                        "unity_scene_name": "TechLab",
                        "max_capacity": 30,
                    },
                ],
                "syllabus": [],
                "is_active": True,
                "created_at": now,
            },
            {
                "code": "PH201",
                "title": "Modern Physics",
                "description": "Physics course",
                "instructor_id": None,
                "scenes": [],
                "syllabus": [],
                "is_active": True,
                "created_at": now,
            },
            {
                "code": "NT401",
                "title": "Network Security",
                "description": "Security course",
                "instructor_id": None,
                "scenes": [],
                "syllabus": [],
                "is_active": True,
                "created_at": now,
            },
        ]
    )

    for template in PLACEMENT_COMPANY_TEMPLATES:
        await db.placement_company_templates.update_one(
            {"company_key": template["company_key"], "role_key": template["role_key"]},
            {"$set": template},
            upsert=True,
        )

    for node in CS301_KNOWLEDGE_NODES:
        await db.knowledge_nodes.update_one(
            {"course_id": cs301_id, "node_key": node["node_key"]},
            {"$set": {**node, "course_id": cs301_id}},
            upsert=True,
        )

    await db.interactive_objects.insert_many(
        [
            {
                "course_id": cs301_id,
                "scene_id": "tech_lab",
                "object_id": "cpu_chip_01",
                "display_name": "CPU Chip",
                "description": "CPU model",
                "knowledge_tags": ["hardware"],
                "animation_triggers": ["highlight_pins"],
                "difficulty_level": 2,
            },
            {
                "course_id": cs301_id,
                "scene_id": "tech_lab",
                "object_id": "circuit_board_01",
                "display_name": "Circuit Board",
                "description": "PCB",
                "knowledge_tags": ["electronics"],
                "animation_triggers": ["pulse_trace"],
                "difficulty_level": 2,
            },
            {
                "course_id": cs301_id,
                "scene_id": "tech_lab",
                "object_id": "microscope_01",
                "display_name": "Microscope",
                "description": "Lab microscope",
                "knowledge_tags": ["lab"],
                "animation_triggers": ["zoom_in"],
                "difficulty_level": 1,
            },
            {
                "course_id": cs301_id,
                "scene_id": "tech_lab",
                "object_id": "logic_gate_01",
                "display_name": "Logic Gate",
                "description": "AND gate demo",
                "knowledge_tags": ["logic"],
                "animation_triggers": ["simulate"],
                "difficulty_level": 3,
            },
            {
                "course_id": cs301_id,
                "scene_id": "tech_lab",
                "object_id": "beaker_01",
                "display_name": "Beaker",
                "description": "Chemical beaker",
                "knowledge_tags": ["chemistry"],
                "animation_triggers": ["pour"],
                "difficulty_level": 1,
            },
        ]
    )
    yield
