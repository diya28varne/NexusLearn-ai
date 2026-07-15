"""Seed MongoDB with courses, scenes, and sample syllabus data."""

from __future__ import annotations

import asyncio
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from bson import ObjectId

# Allow running as: python scripts/seed_database.py
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core.config import get_settings
from app.infrastructure.database.mongodb import close_mongo_connection, connect_to_mongo
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_media_repository import MongoMediaRepository
from app.infrastructure.database.repositories.mongo_object_repository import MongoInteractiveObjectRepository
from app.infrastructure.seed.placement_templates import PLACEMENT_COMPANY_TEMPLATES
from app.infrastructure.seed.knowledge_graph import CS301_KNOWLEDGE_NODES

SHARED = ROOT.parent / "shared" / "constants"

DEMO_VIDEO_URL = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"
DEMO_SLIDE_BASE = "https://placehold.co/1280x720"

SCENE_DEFINITIONS = {
    "main_tower": {
        "display_name": "Main Tower",
        "unity_scene_name": "MainTower",
        "max_capacity": 50,
    },
    "lecture_hall": {
        "display_name": "Lecture Hall",
        "unity_scene_name": "LectureHall",
        "max_capacity": 40,
    },
    "tech_lab": {
        "display_name": "Tech Lab",
        "unity_scene_name": "TechLab",
        "max_capacity": 30,
    },
    "library": {
        "display_name": "Library",
        "unity_scene_name": "Library",
        "max_capacity": 35,
    },
}

COURSE_DETAILS = {
    "CS301": {
        "description": "Core data structures, algorithm analysis, and problem-solving for computing students.",
        "syllabus": [
            {
                "week": 1,
                "topic": "Arrays & Linked Lists",
                "learning_objectives": ["Implement dynamic arrays", "Compare list structures"],
            },
            {
                "week": 2,
                "topic": "Stacks & Queues",
                "learning_objectives": ["Apply LIFO/FIFO patterns", "Solve parsing problems"],
            },
            {
                "week": 3,
                "topic": "Trees & BST",
                "learning_objectives": ["Traverse binary trees", "Analyze search complexity"],
            },
        ],
    },
    "PH201": {
        "description": "Quantum mechanics foundations, relativity concepts, and modern physics experiments.",
        "syllabus": [
            {
                "week": 1,
                "topic": "Wave-Particle Duality",
                "learning_objectives": ["Explain double-slit experiments", "Interpret de Broglie wavelength"],
            },
            {
                "week": 2,
                "topic": "Special Relativity",
                "learning_objectives": ["Apply Lorentz transformations", "Analyze time dilation"],
            },
        ],
    },
    "NT401": {
        "description": "Network defense, cryptography, threat modeling, and secure system design.",
        "syllabus": [
            {
                "week": 1,
                "topic": "Security Fundamentals",
                "learning_objectives": ["Define CIA triad", "Map attack surfaces"],
            },
            {
                "week": 2,
                "topic": "Cryptography",
                "learning_objectives": ["Compare symmetric vs asymmetric encryption", "Implement key exchange basics"],
            },
        ],
    },
}


def load_course_catalog() -> dict:
    with open(SHARED / "course_codes.json", encoding="utf-8") as handle:
        return json.load(handle)


def build_course_document(entry: dict) -> dict:
    code = entry["code"]
    details = COURSE_DETAILS.get(code, {})
    scenes = []
    for scene_id in entry["scenes"]:
        scene_meta = SCENE_DEFINITIONS[scene_id]
        scenes.append(
            {
                "scene_id": scene_id,
                "display_name": scene_meta["display_name"],
                "unity_scene_name": scene_meta["unity_scene_name"],
                "max_capacity": scene_meta["max_capacity"],
            }
        )

    return {
        "code": code,
        "title": entry["title"],
        "description": details.get("description", ""),
        "instructor_id": None,
        "scenes": scenes,
        "syllabus": details.get("syllabus", []),
        "is_active": True,
        "created_at": datetime.now(UTC),
    }


async def seed_media(db, course_code: str, course_id) -> None:
    media_repo = MongoMediaRepository(db)
    lesson_id = "week_1_intro"
    assets = [
        {
            "course_id": course_id,
            "lesson_id": lesson_id,
            "type": "slide",
            "title": "Welcome Slide",
            "storage_url": f"{DEMO_SLIDE_BASE}/1e293b/ffffff?text=CS301+Welcome",
            "thumbnail_url": f"{DEMO_SLIDE_BASE}/320x180/1e293b/ffffff?text=Slide+1",
            "page_count": 3,
        },
        {
            "course_id": course_id,
            "lesson_id": lesson_id,
            "type": "slide",
            "title": "Course Overview",
            "storage_url": f"{DEMO_SLIDE_BASE}/334155/ffffff?text=Course+Overview",
            "thumbnail_url": f"{DEMO_SLIDE_BASE}/320x180/334155/ffffff?text=Slide+2",
            "page_count": 3,
        },
        {
            "course_id": course_id,
            "lesson_id": lesson_id,
            "type": "video",
            "title": "Intro Lecture Recording",
            "storage_url": DEMO_VIDEO_URL,
            "thumbnail_url": f"{DEMO_SLIDE_BASE}/320x180/0f172a/ffffff?text=Video",
            "duration_seconds": 596,
        },
        {
            "course_id": course_id,
            "lesson_id": lesson_id,
            "type": "pdf",
            "title": "Syllabus PDF",
            "storage_url": f"{DEMO_SLIDE_BASE}/475569/ffffff?text=Syllabus+PDF",
            "page_count": 1,
        },
    ]
    for asset in assets:
        await media_repo.upsert_seed(asset)
    print(f"  Seeded {len(assets)} media assets for {course_code}")


async def seed_interactive_objects(db, course_id) -> None:
    repo = MongoInteractiveObjectRepository(db)
    objects = [
        {
            "course_id": course_id,
            "scene_id": "tech_lab",
            "object_id": "cpu_chip_01",
            "display_name": "CPU Chip",
            "description": "Central Processing Unit — executes instructions and processes data.",
            "knowledge_tags": ["hardware", "architecture", "cs301"],
            "animation_triggers": ["highlight_pins", "spin"],
            "difficulty_level": 2,
            "prefab_reference": "CPU_Model",
        },
        {
            "course_id": course_id,
            "scene_id": "tech_lab",
            "object_id": "circuit_board_01",
            "display_name": "Circuit Board",
            "description": "Printed circuit board connecting electronic components.",
            "knowledge_tags": ["electronics", "circuits"],
            "animation_triggers": ["pulse_trace", "highlight"],
            "difficulty_level": 2,
            "prefab_reference": "CircuitBoard",
        },
        {
            "course_id": course_id,
            "scene_id": "tech_lab",
            "object_id": "microscope_01",
            "display_name": "Digital Microscope",
            "description": "Magnifies microstructures for lab observation.",
            "knowledge_tags": ["lab_equipment", "observation"],
            "animation_triggers": ["zoom_in"],
            "difficulty_level": 1,
            "prefab_reference": "Microscope",
        },
        {
            "course_id": course_id,
            "scene_id": "tech_lab",
            "object_id": "logic_gate_01",
            "display_name": "Logic Gate Demo",
            "description": "Interactive AND gate simulation for boolean logic.",
            "knowledge_tags": ["logic_gates", "boolean_algebra"],
            "animation_triggers": ["simulate"],
            "difficulty_level": 3,
            "prefab_reference": "LogicGateDemo",
        },
        {
            "course_id": course_id,
            "scene_id": "tech_lab",
            "object_id": "beaker_01",
            "display_name": "Chemical Beaker",
            "description": "Lab glassware for mixing and observing chemical reactions.",
            "knowledge_tags": ["chemistry", "lab_safety"],
            "animation_triggers": ["pour", "bubble"],
            "difficulty_level": 1,
            "prefab_reference": "ChemicalBeaker",
        },
        {
            "course_id": course_id,
            "scene_id": "library",
            "object_id": "book_algorithms_01",
            "display_name": "Introduction to Algorithms",
            "description": "Classic algorithms textbook — CLRS reference.",
            "knowledge_tags": ["algorithms", "reference"],
            "animation_triggers": ["open_book"],
            "difficulty_level": 2,
            "prefab_reference": "Book_Algorithms",
        },
        {
            "course_id": course_id,
            "scene_id": "library",
            "object_id": "book_networks_01",
            "display_name": "Computer Networking",
            "description": "Fundamentals of network protocols and architecture.",
            "knowledge_tags": ["networking", "reference"],
            "animation_triggers": ["open_book"],
            "difficulty_level": 2,
            "prefab_reference": "Book_Networks",
        },
    ]
    for obj in objects:
        await repo.upsert_seed(obj)
    print(f"  Seeded {len(objects)} interactive objects")


async def seed_demo_analytics(db, cs301_id) -> None:
    """Seed dashboard demo metrics, AI logs, and sample weak areas."""
    from datetime import timedelta

    now = datetime.now(UTC)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = today - timedelta(days=1)

    await db.analytics_daily.update_one(
        {"date": yesterday},
        {
            "$set": {
                "date": yesterday,
                "students_online_peak": 235,
                "active_sessions_count": 14,
                "labs_running": 2,
                "ai_queries_count": 980,
                "ai_avg_latency_ms": 4600,
                "course_breakdown": {"CS301": {"sessions": 10, "ai_queries": 620}},
            }
        },
        upsert=True,
    )

    await db.analytics_daily.update_one(
        {"date": today},
        {
            "$set": {
                "date": today,
                "students_online_peak": 247,
                "active_sessions_count": 18,
                "labs_running": 3,
                "ai_queries_count": 1200,
                "ai_avg_latency_ms": 4800,
                "course_breakdown": {"CS301": {"sessions": 12, "ai_queries": 780}},
            }
        },
        upsert=True,
    )

    dev_user = await db.users.find_one({"firebase_uid": "dev-user-001"})
    if not dev_user:
        dev_user_id = (await db.users.insert_one(
            {
                "firebase_uid": "dev-user-001",
                "email": "dev.student@virtualcampus.ai",
                "display_name": "Dev Student",
                "role": "student",
                "avatar_config": {"skin_tone": "medium", "outfit_id": "default_01", "accessory_ids": []},
                "preferences": {
                    "voice_enabled": True,
                    "preferred_llm_tone": "friendly",
                    "accessibility": {"subtitles": True, "font_scale": 1.0},
                },
                "enrolled_courses": [cs301_id],
                "last_active_at": now,
                "created_at": now,
                "updated_at": now,
            }
        )).inserted_id
    else:
        dev_user_id = dev_user["_id"]
        await db.users.update_one({"_id": dev_user_id}, {"$set": {"last_active_at": now}})

    weak_topics = [
        ("Binary Search Trees", 0.35),
        ("Graph Traversal", 0.42),
        ("Recursion", 0.55),
    ]
    for topic, mastery in weak_topics:
        await db.weak_areas.update_one(
            {"user_id": dev_user_id, "course_id": cs301_id, "topic": topic},
            {
                "$set": {
                    "mastery_level": mastery,
                    "error_count": 3 if mastery < 0.4 else 1,
                    "recommended_revision": mastery < 0.5,
                    "last_error_at": now,
                    "updated_at": now,
                }
            },
            upsert=True,
        )

    topic_mastery = {}
    for topic, mastery in weak_topics:
        topic_mastery[topic] = {
            "score": mastery,
            "error_count": 3 if mastery < 0.4 else 1,
            "last_seen": now,
        }

    knowledge_score = round(sum(m for _, m in weak_topics) / len(weak_topics), 3)
    twin_dimensions = {
        "learning_speed": 0.62,
        "focus_level": 0.71,
        "memory_retention": 0.55,
        "confidence_level": 0.48,
        "attendance_rate": 0.88,
        "coding_ability": 0.35,
        "communication_skills": 0.40,
        "interview_readiness": 0.52,
        "career_goal": "google_swe_intern",
        "learning_style": "practical",
    }

    await db.digital_twins.update_one(
        {"user_id": dev_user_id, "course_id": cs301_id},
        {
            "$set": {
                "user_id": dev_user_id,
                "course_id": cs301_id,
                "version": 1,
                "updated_at": now,
                "dimensions": twin_dimensions,
                "topic_mastery": topic_mastery,
                "inferred_signals": {
                    "prefers_voice": True,
                    "avg_session_minutes": 38,
                    "peak_focus_hour_utc": 14,
                },
            }
        },
        upsert=True,
    )

    for day_offset in range(6, -1, -1):
        snap_date = (now - timedelta(days=day_offset)).strftime("%Y-%m-%d")
        score = round(knowledge_score - day_offset * 0.02, 3)
        await db.twin_snapshots.update_one(
            {"user_id": dev_user_id, "course_id": cs301_id, "date": snap_date},
            {
                "$set": {
                    "knowledge_score": max(0.0, score),
                    "dimensions": twin_dimensions,
                    "updated_at": now,
                },
                "$setOnInsert": {
                    "user_id": dev_user_id,
                    "course_id": cs301_id,
                    "date": snap_date,
                    "created_at": now,
                },
            },
            upsert=True,
        )

    await db.ai_interaction_logs.delete_many({"context.course_code": "CS301"})
    for hour in range(8):
        ts = today.replace(hour=8 + hour)
        if ts > now:
            break
        await db.ai_interaction_logs.insert_one(
            {
                "user_id": dev_user_id,
                "interaction_type": "chat",
                "input_text": "Explain trees",
                "output_text": "Sample AI reply for dashboard seed.",
                "context": {"course_code": "CS301", "scene_id": "tech_lab"},
                "llm_provider": "mock",
                "llm_model": "mock-v1",
                "latency_ms": 4200 + hour * 120,
                "token_count": {},
                "created_at": ts,
            }
        )

    await db.quiz_results.update_one(
        {"user_id": dev_user_id, "quiz_id": "seed-quiz-001"},
        {
            "$set": {
                "user_id": dev_user_id,
                "quiz_id": "seed-quiz-001",
                "course_id": cs301_id,
                "score_percent": 72.0,
                "taken_at": now - timedelta(days=1),
            }
        },
        upsert=True,
    )

    print("  Seeded demo analytics, weak areas, digital twin, and AI logs")

    for template in PLACEMENT_COMPANY_TEMPLATES:
        await db.placement_company_templates.update_one(
            {"company_key": template["company_key"], "role_key": template["role_key"]},
            {"$set": template},
            upsert=True,
        )
    print("  Seeded placement company templates (Phase F)")
    await seed_sample_library(db, cs301_id, dev_user_id)


async def seed_knowledge_graph(db, cs301_id) -> None:
    for node in CS301_KNOWLEDGE_NODES:
        await db.knowledge_nodes.update_one(
            {"course_id": cs301_id, "node_key": node["node_key"]},
            {"$set": {**node, "course_id": cs301_id}},
            upsert=True,
        )
    print(f"  Seeded {len(CS301_KNOWLEDGE_NODES)} knowledge graph nodes for CS301")


SAMPLE_LIBRARY_TEXT = """
Binary Search Trees (BST) store keys in sorted order. For every node, left subtree keys are
smaller and right subtree keys are larger. Search, insert, and delete average O(log n) time.

Graph Traversal includes Breadth-First Search (BFS) and Depth-First Search (DFS).
BFS uses a queue and explores level by level. DFS uses a stack or recursion to go deep first.
These algorithms underpin shortest path and connectivity problems.

Recursion solves problems by breaking them into smaller identical subproblems.
Every recursive function needs a base case to terminate.
""".strip()


async def seed_sample_library(db, cs301_id, dev_user_id) -> None:
    """Seed a demo library document with vector chunks for RAG."""
    from app.infrastructure.library.chunker import chunk_text
    from app.infrastructure.library.embedder import Embedder
    from app.infrastructure.vectors import get_vector_store
    from app.infrastructure.vectors.memory_vector_store import VectorRecord

    settings = get_settings()
    now = datetime.now(UTC)
    doc_id = ObjectId()
    title = "Algorithms Study Guide"

    await db.library_documents.update_one(
        {"_id": doc_id},
        {
            "$set": {
                "_id": doc_id,
                "user_id": dev_user_id,
                "course_id": cs301_id,
                "course_code": "CS301",
                "title": title,
                "filename": "algorithms_guide.txt",
                "content_type": "text/plain",
                "full_text": SAMPLE_LIBRARY_TEXT,
                "text_preview": SAMPLE_LIBRARY_TEXT[:500],
                "chunk_count": 0,
                "status": "processing",
                "uploaded_at": now,
                "updated_at": now,
            }
        },
        upsert=True,
    )

    chunks = chunk_text(SAMPLE_LIBRARY_TEXT)
    embedder = Embedder(settings)
    embeddings = await embedder.embed(chunks)
    store = get_vector_store(settings)
    records = [
        VectorRecord(
            chunk_id=f"{doc_id}_{i}",
            text=chunk,
            embedding=emb,
            metadata={
                "document_id": str(doc_id),
                "document_title": title,
                "course_code": "CS301",
                "chunk_index": i,
            },
        )
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings, strict=False))
    ]
    await store.upsert_chunks("library_cs301", records)
    await db.library_documents.update_one(
        {"_id": doc_id},
        {"$set": {"status": "ready", "chunk_count": len(chunks), "updated_at": now}},
    )
    print("  Seeded sample library document with RAG chunks")


async def seed() -> None:
    settings = get_settings()
    db = await connect_to_mongo(settings)
    repo = MongoCourseRepository(db)

    config = load_course_catalog()
    seeded = []
    for entry in config["courses"]:
        doc = build_course_document(entry)
        course = await repo.upsert_seed(doc)
        seeded.append(course.code)
        print(f"Seeded course: {course.code} — {course.title} ({len(course.scenes)} scenes)")

        if course.code == "CS301":
            course_doc = await db.courses.find_one({"code": "CS301"})
            if course_doc:
                await seed_media(db, "CS301", course_doc["_id"])
                await seed_interactive_objects(db, course_doc["_id"])
                await seed_demo_analytics(db, course_doc["_id"])
                await seed_knowledge_graph(db, course_doc["_id"])

    await close_mongo_connection()
    print(f"\nDone. Seeded {len(seeded)} courses: {', '.join(seeded)}")


if __name__ == "__main__":
    asyncio.run(seed())
