# NexusLearn AI — Phased Implementation Roadmap

> **Rule:** One bounded Cursor prompt per phase. Review + merge before starting the next.

---

## Overview

| Phase | Name | Duration (est.) | Modules | Status |
|-------|------|-----------------|---------|--------|
| **A** | Foundation (SVCR) | — | M1, M2, M3, M8, M17, M28 | ✅ Done |
| **B** | Digital Twin v1 | 1–2 weeks | M4 | ✅ Done |
| **C** | Adaptive Learning v1 | 1–2 weeks | M5, M6 | ✅ Done |
| **D** | AI Library + Knowledge Graph | 2 weeks | M14, M18 | ✅ Done |
| **E** | Coding Playground | 1–2 weeks | M10, M9 | ✅ Done |
| **F** | Career & Placement | 2–3 weeks | M11, M12, M13, M30 | ⬜ |
| **G** | Teacher / Admin / Parent | 2 weeks | M25, M26, M27 | ⬜ |
| **H** | Planner + Gamification + Forgetting | 2 weeks | M16, M19, M23 | ⬜ |
| **I** | Lecture Pipeline + Translation | 2 weeks | M15, M24 | ⬜ |
| **J** | Multiplayer + Web R3F Campus | 2–3 weeks | M20, M2 (web) | ⬜ |
| **K** | Recommendations + Campus Expansion | 2 weeks | M29, M2 (VR zones) | ⬜ |
| **L** | Optional Sensors + ML Twin | Ongoing | M21, M22, ML | ⬜ |

---

## Phase A — Foundation ✅ (Complete)

**What shipped:** Smart Virtual Classroom Phases 1–7

- FastAPI backend, MongoDB, Firebase auth stub
- Unity campus: Main Tower, Lecture Hall, Tech Lab, Library
- AI tutor: chat, quiz generation, explain-object
- Interactive labs: circuit simulator, library books
- Analytics API + Next.js dashboard
- Docker, CI/CD, K8s, production hardening

**Cursor prompt used:** Incremental phase prompts (Phase 1–7).

---

## Phase B — Digital Twin v1 ⭐ (Recommended Next)

**Goal:** Full learner model API; migrate from `weak_areas` seed.

### Scope

- MongoDB collections: `digital_twins`, `twin_snapshots`, `twin_events`
- REST: `GET/PATCH /api/v1/twin/me`, history, topics, goal
- Twin updater worker (Celery or inline async): consume quiz/session events
- Web: `/twin` page with dimension radar + topic mastery chart
- Unity: wrist HUD showing next weak topic (read-only)
- Migration script: `weak_areas` → `topic_mastery`
- Tests: integration tests for twin CRUD + event updates
- README rebrand header → NexusLearn AI

### Out of scope

- ML inference, PostgreSQL, adaptive routing

### Cursor prompt

> Implement NexusLearn Phase B — Digital Twin v1 per `docs/NEXUSLEARN_DIGITAL_TWIN.md`, `docs/NEXUSLEARN_DATABASE_SCHEMA.md`, and `docs/NEXUSLEARN_ROADMAP.md`. Extend existing `weak_areas` and analytics. Add twin API, updater pipeline, web twin page, and migration. No adaptive engine yet.

### Exit criteria

- [ ] Twin updates after quiz submit
- [ ] `/twin/me` returns all 13 dimensions (defaults OK)
- [ ] Web chart shows 30-day learning curve
- [ ] 25+ backend tests passing

---

## Phase C — Adaptive Learning v1

**Goal:** Personalized "what to study next" for each student.

### Scope

- `GET /api/v1/adaptive/next` with scoring pipeline
- Learning style inference (rule-based)
- Web home widget: "Recommended next: …"
- Unity portal highlight for recommended zone
- Knowledge graph seed (nodes + edges for one course)

### Cursor prompt

> Implement NexusLearn Phase C per `docs/NEXUSLEARN_ADAPTIVE_ENGINE.md`. Rule-based next-lesson engine only. Integrate with Digital Twin from Phase B.

---

## Phase D — AI Library + Knowledge Graph

**Goal:** Upload PDF → RAG → summaries, flashcards, MCQs.

### Scope

- ChromaDB in Docker Compose
- `/library/*` endpoints
- Ingest pipeline (Celery)
- Web library UI + interactive knowledge graph (D3 or React Flow)
- Tutor RAG context from library chunks

---

## Phase E — Coding Playground

**Goal:** Monaco editor + sandbox execution + AI code review.

### Scope

- `/code/run`, `/code/review`
- Docker sandbox for Python/JS (seccomp, timeout)
- Twin updates on submission
- AI Lab Assistant hooks for error explanation

---

## Phase F — Career & Placement ⭐ ✅

**Goal:** Resume scoring, mock interviews, company readiness %.

### Scope

- PostgreSQL: `placement_company_templates`
- `/career/*`, `/interviews/mock/*`
- Web: readiness dashboard (Google 74%, Microsoft 81%, …)
- Voice mock interview (Whisper STT + rubric LLM)
- Twin dimensions: `communication_skills`, `interview_readiness`

---

## Phase G — Teacher / Admin / Parent Dashboards

**Goal:** Role-based dashboards with class analytics.

### Scope

- RBAC middleware (student | teacher | admin | parent)
- Teacher heat maps, weak topic aggregation
- Parent read-only view
- Admin user/course CRUD
- Audit logs for admin actions

---

## Phase H — Planner + Gamification + Forgetting Curve

**Goal:** Daily plans, XP/badges, spaced revision scheduler.

### Scope

- `/planner/*` — daily/weekly/semester plans from adaptive queue
- Gamification on twin events (XP, badges)
- Celery beat: forgetting curve → revision recommendations
- Notifications (email or web push stub)

---

## Phase I — Lecture Recorder + Translation

**Goal:** Upload lecture audio/video → STT → summary → quiz.

### Scope

- Whisper pipeline
- `/lectures/upload`, processing status
- AI translation layer on tutor responses (50+ languages config)

---

## Phase J — Multiplayer + Web R3F Campus

**Goal:** Collaboration + browser 3D campus.

### Scope

- WebSocket collab rooms
- Pair programming session sync
- React Three Fiber campus with zone portals
- Voice chat integration (LiveKit or similar)

---

## Phase K — Recommendations + VR Campus Expansion

**Goal:** Content recommendations + 4 new Unity zones.

### Scope

- Recommendation engine (books, videos, hackathons from twin gaps)
- Unity scenes: Auditorium, Innovation Hub, Placement Cell, AI Research Center
- Ready Player Me avatar integration (optional)

---

## Phase L — Optional / Advanced

- Emotion recognition (webcam)
- Eye tracking (OpenXR)
- ML-based twin scoring
- Microservice extraction (tutor, twin, content services)
- Mobile app (React Native)

---

## Dependency Graph

```mermaid
flowchart TD
    A[Phase A Foundation] --> B[Phase B Digital Twin]
    B --> C[Phase C Adaptive]
    B --> E[Phase E Playground]
    B --> F[Phase F Career]
    C --> H[Phase H Planner]
    D[Phase D Library] --> C
    B --> G[Phase G Dashboards]
    F --> G
    C --> J[Phase J Multiplayer]
    A --> J
    H --> K[Phase K Recommendations]
    F --> K
```

---

## Recruiter Demo Milestones

| Milestone | Phases | Demo story |
|-----------|--------|------------|
| **MVP** | A | VR campus + AI tutor + analytics |
| **Personalization** | A + B + C | "Two students, two paths" |
| **Full stack** | A–F | Twin → adaptive → mock interview → readiness % |
| **Production** | A–G + H | Role-based dashboards, CI/CD, Docker |

---

## Review Before Phase B

- [ ] Architecture docs approved (`docs/NEXUSLEARN_INDEX.md`)
- [ ] Product name **NexusLearn AI** confirmed
- [ ] PostgreSQL deferred until Phase F (OK for B–E)
- [ ] Celery + Redis added to local Docker Compose in Phase B
