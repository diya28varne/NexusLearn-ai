# NexusLearn AI

> *The World's First AI-Powered Adaptive Virtual University*  
> *Every student gets a different university experience based on how they learn.*

An immersive VR + web platform where students learn inside a virtual campus with AI tutoring, interactive labs, a **Student Digital Twin**, and adaptive learning paths.

**Foundation:** This repo began as *Smart Virtual Classroom* (Phases 1–7, complete). NexusLearn AI extends it with personalization, career readiness, and production-grade architecture — see [NexusLearn planning docs](docs/NEXUSLEARN_INDEX.md).
## Overview

| Layer | Technology |
|-------|------------|
| VR Client | Unity 6, XR Interaction Toolkit, C# |
| Web Dashboard | Next.js 14, React, Tailwind CSS |
| Backend | FastAPI, Python 3.11+ |
| Database | MongoDB (primary), Firebase (auth & realtime presence) |
| AI | LLM providers (OpenAI, Gemini, Llama 3 via compatible APIs) |
| Communication | REST + WebSocket (realtime events) |

## Repository Structure

```
AI-Powered-Smart-Virtual-Classroom/
├── unity/                    # Unity 6 VR client
├── backend/                  # FastAPI application
├── ai-services/              # LLM orchestration & prompts
├── web-dashboard/            # VirtualCampus AI web UI (Phase 6)
├── shared/                   # OpenAPI specs, DTOs, constants
├── infrastructure/           # Docker, CI/CD, deployment
├── docs/                     # Architecture & design documents
└── scripts/                  # Setup & utility scripts
```

## Documentation Index

### NexusLearn AI (Phase 0 — Architecture)

| Document | Description |
|----------|-------------|
| [**NexusLearn Index**](docs/NEXUSLEARN_INDEX.md) | Start here — vision, review checklist, Cursor prompts |
| [Vision & 30 Modules](docs/NEXUSLEARN_VISION.md) | Product vision, module map, differentiators |
| [SRS](docs/NEXUSLEARN_SRS.md) | Personas, use cases, requirements |
| [Architecture](docs/NEXUSLEARN_ARCHITECTURE.md) | Bounded contexts, events, security, deployment |
| [Digital Twin](docs/NEXUSLEARN_DIGITAL_TWIN.md) | Learner model schema and update pipeline |
| [Adaptive Engine](docs/NEXUSLEARN_ADAPTIVE_ENGINE.md) | Personalization and forgetting curve |
| [Database Schema](docs/NEXUSLEARN_DATABASE_SCHEMA.md) | PostgreSQL + MongoDB + vector store |
| [API Overview](docs/NEXUSLEARN_API_OVERVIEW.md) | Planned endpoint domains |
| [React + Unity Clients](docs/NEXUSLEARN_CLIENTS.md) | Web vs VR split, scene hierarchy |
| [Phased Roadmap](docs/NEXUSLEARN_ROADMAP.md) | 12-phase delivery plan (bounded Cursor prompts) |
| [Migration from SVCR](docs/NEXUSLEARN_MIGRATION.md) | What to keep, extend, and rename |

### Smart Virtual Classroom (Implemented — Phases 1–7)

| Document | Description |
|----------|-------------|
| [Architecture](docs/ARCHITECTURE.md) | System design, layers, data flow, API overview |
| [Database Schema](docs/DATABASE_SCHEMA.md) | MongoDB collections, Firebase paths, indexes |
| [API Specification](docs/API_SPECIFICATION.md) | REST endpoints, request/response contracts |
| [Unity Scene Hierarchy](docs/UNITY_SCENE_HIERARCHY.md) | Scenes, prefabs, script organization |
| [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md) | Original SVCR phased delivery |
| [Phase 6 Dashboard](docs/PHASE6_ANALYTICS_DASHBOARD.md) | Analytics API + web dashboard |
| [Phase 7 Hardening](docs/PHASE7_HARDENING_DEPLOYMENT.md) | Production deploy, CI/CD, Quest profiling |
| [Phase B Digital Twin](docs/PHASEB_DIGITAL_TWIN.md) | Twin API, web `/twin` page, migration |
| [Phase C Adaptive Learning](docs/PHASEC_ADAPTIVE_LEARNING.md) | `/adaptive/next`, knowledge graph, web widget |
| [Phase D AI Library](docs/PHASED_AI_LIBRARY.md) | RAG upload/search, summarize, flashcards |
| [Phase E Coding Playground](docs/PHASEE_CODING_PLAYGROUND.md) | Run code, AI review, Monaco editor |
| [Runbook](docs/RUNBOOK.md) | Operations and incident response |
| [Deployment](docs/DEPLOYMENT.md) | Local dev, staging, and production setup |

## Quick Start (After Implementation)

### Prerequisites

- Unity 6 (6000.x) with Android/Standalone VR modules
- Python 3.11+
- MongoDB 7+
- Node.js 20+ (web dashboard)
- Meta Quest / PC VR headset (for VR testing)

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # Configure MongoDB, Firebase, LLM keys
uvicorn app.main:app --reload
```

### Web Dashboard (Phase 6)

```bash
cd web-dashboard
cp .env.example .env.local
npm install
npm run dev
```

Open http://localhost:3000 — requires backend with `DEV_AUTH_BYPASS=true`.

### Unity

1. Open `unity/SmartVirtualClassroom/` in Unity Hub.
2. Install packages: XR Interaction Toolkit, XR Plugin Management, TextMeshPro.
3. Set API base URL in `Assets/Resources/Config/AppConfig.asset`.
4. Build for target platform (Standalone Windows / Android).

## Core Features (Shipped — Phase A)

- **Virtual Campus** — 3D environments: Main Tower, Lecture Hall, Tech Lab, Library
- **Smart Classroom** — Whiteboard, media display, student avatars
- **AI Tutor** — Voice/text tutoring, context-aware explanations, auto-quizzes
- **Interactive Learning** — Clickable 3D objects trigger AI explanations
- **Progress Analytics** — Scores, weak areas, web dashboard

## Planned (NexusLearn Phases F–L)

- **Digital Twin** — ✅ Shipped (Phase B)
- **Adaptive Learning** — ✅ Shipped (Phase C)
- **AI Library + Knowledge Graph** — ✅ Shipped (Phase D)
- **Coding Playground** — ✅ Shipped (Phase E)
- **Career & Placement** — ✅ Shipped (Phase F) — mock interviews, company readiness, game-style Main Tower roadmaps
- **Teacher / Admin / Parent dashboards** — Role-based analytics

See [Phased Roadmap](docs/NEXUSLEARN_ROADMAP.md) for implementation order.
## License

Proprietary — All rights reserved.
