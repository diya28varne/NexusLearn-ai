# NexusLearn AI — Vision & Module Map

## Problem

Traditional LMS platforms (Google Classroom, Moodle, Canvas) deliver **identical content** to every student. They do not model how each person learns, forgets, or prepares for careers.

## Solution

NexusLearn AI maintains a **Student Digital Twin** — a continuously updated model of knowledge, behavior, and goals — and uses it to personalize:

- Explanations and difficulty (AI Tutor)
- VR lab sequences (Virtual Campus)
- Quizzes, revision, and spacing (Forgetting Curve)
- Projects, resume, and interviews (Placement Engine)

**Every student's university path becomes unique.**

---

## Product Surfaces

| Surface | User | Technology |
|---------|------|------------|
| **VR Campus** | Student (immersive) | Unity 6 + XRI |
| **Web University** | Student, Teacher, Parent | React + R3F + shadcn |
| **Admin Console** | Admin, Department heads | React dashboard |
| **Mobile (future)** | Notifications, quick revision | React Native |

---

## 30 Modules — Grouped by Domain

### Core Platform (M1, M28)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 1 | Authentication | ✅ Partial | Firebase + JWT; add OAuth, RBAC tiers |
| 28 | Security | ✅ Partial | Rate limits, prod validation; add audit logs |

### Campus & Content (M2, M7, M8, M14, M15)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 2 | Virtual Campus | ✅ Partial | 4 zones built; expand to 8+ buildings |
| 7 | AI Whiteboard | 🔶 Partial | Stroke sync exists; add AI-drawn diagrams |
| 8 | Smart Virtual Labs | ✅ Partial | Tech Lab + circuit sim; add OS/Net/DB labs |
| 14 | AI Library | ✅ Phase D | Upload, RAG search, summarize, flashcards |
| 15 | Lecture Recorder | ⬜ Planned | STT → summary → quiz pipeline |

### AI & Personalization (M3, M4, M5, M6, M9, M19, M21–24, M29)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 3 | AI Tutor | ✅ Partial | Chat, quiz, explain-object, voice stub |
| 4 | **Digital Twin** ⭐ | ✅ Phase B | Twin API, quiz hooks, web dashboard |
| 5 | **Adaptive Engine** ⭐ | ✅ Phase C | `/adaptive/next` scoring pipeline |
| 6 | Learning Style Detection | ✅ Phase C | Rule-based inference from twin signals |
| 9 | AI Lab Assistant | 🔶 Partial | stderr hints + AI review in playground |
| 19 | Gamification | ⬜ Planned | XP, badges on twin events |
| 21 | Emotion Recognition | ⬜ Optional | Webcam / voice sentiment |
| 22 | Eye Tracking | ⬜ Optional | VR/OpenXR extensions |
| 23 | Forgetting Curve | ⬜ Planned | Spaced revision scheduler |
| 24 | AI Translation | ⬜ Planned | 50+ languages on tutor + captions |
| 29 | Recommendation Engine | ⬜ Planned | Books, videos, hackathons |

### Career & Placement (M11–13, M30)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 11 | AI Resume Builder | ⬜ Planned | ATS + skill gap from twin |
| 12 | AI Career Mentor | ⬜ Planned | Roadmaps per company target |
| 13 | Mock Interview | ⬜ Planned | Voice + rubric scoring |
| 30 | **Placement Readiness** ⭐ | ⬜ Planned | Company-specific readiness % |

### Developer & Learning Tools (M10, M18)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 10 | Coding Playground | ✅ Phase E | Monaco UI, run, AI review, twin updates |
| 18 | Knowledge Graph | ✅ Phase D | Interactive graph UI + `/library/knowledge-graph` |

### Collaboration (M20)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 20 | Multiplayer | ⬜ Planned | Voice, pair programming, group labs |

### Planning & Analytics (M16, M17, M25–27)

| # | Module | MVP | Notes |
|---|--------|-----|-------|
| 16 | AI Planner | ⬜ Planned | Daily/semester/placement plans |
| 17 | Analytics Dashboard | ✅ Partial | Overview, progress, AI perf |
| 25 | Teacher Dashboard | ⬜ Planned | Class heat maps, weak topics |
| 26 | Parent Dashboard | ⬜ Planned | Read-only performance |
| 27 | Admin Dashboard | ⬜ Planned | Users, departments, reports |

**Legend:** ✅ Partial = shipped in SVCR | 🔶 Seed = data model started | ⬜ Planned

---

## Tech Stack (Target)

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Web UI | React 18 + TypeScript + Tailwind + shadcn/ui | Rich dashboards, hiring familiarity |
| 3D Web | Three.js + React Three Fiber | Browser campus without Unity install |
| VR | Unity 6 + XRI + Ready Player Me | Quest/PCVR immersive labs |
| API | FastAPI (modular monolith → services) | Existing codebase, async, OpenAPI |
| Jobs | Celery + Redis | Quiz gen, lecture processing, twin updates |
| OLTP | PostgreSQL | Users, enrollments, billing, placements |
| Documents / events | MongoDB | AI logs, analytics, twin snapshots |
| Vectors | FAISS or ChromaDB | Library RAG, knowledge graph |
| Auth | Firebase Auth + JWT + RBAC | Existing; add OAuth providers |
| AI | OpenAI / Gemini / Ollama + LangChain | Provider abstraction exists |
| Voice | Whisper + ElevenLabs | STT/TTS for tutor and interviews |
| DevOps | Docker, GitHub Actions, Nginx | Phase 7 baseline exists |

---

## Differentiators (Interview Narrative)

1. **Digital Twin** — not just grades; models learning speed, confidence, forgetting
2. **Adaptive path** — Student A gets Lesson 2, Student B gets Lesson 8
3. **VR + Web parity** — same twin drives both clients
4. **Placement Readiness Engine** — measurable % toward Google/Amazon/etc.
5. **Production discipline** — clean architecture, tests, CI/CD, Docker (already demonstrated)
