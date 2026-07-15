# NexusLearn AI — Architecture Index

> **NexusLearn AI** — *The World's First AI-Powered Adaptive Virtual University*  
> Tagline: *Every student gets a different university experience based on how they learn.*

This folder is the **Phase 0 planning package** for evolving the existing Smart Virtual Classroom codebase into a production-grade, recruiter-ready product. **No new implementation starts until architecture is reviewed.**

---

## Documents

| Document | Purpose |
|----------|---------|
| [Vision & Modules](NEXUSLEARN_VISION.md) | Product vision, 30 modules, tech stack |
| [Software Requirements (SRS)](NEXUSLEARN_SRS.md) | Personas, use cases, functional/non-functional requirements |
| [System Architecture](NEXUSLEARN_ARCHITECTURE.md) | Layers, microservice boundaries, security, deployment |
| [Digital Twin Model](NEXUSLEARN_DIGITAL_TWIN.md) | Learner profile schema, update pipeline, scoring |
| [Adaptive Learning Engine](NEXUSLEARN_ADAPTIVE_ENGINE.md) | Personalization logic, learning styles, forgetting curve |
| [Database Schema](NEXUSLEARN_DATABASE_SCHEMA.md) | PostgreSQL + MongoDB + vector store ER design |
| [API Overview](NEXUSLEARN_API_OVERVIEW.md) | Service domains, endpoint groups, events |
| [React + Unity Clients](NEXUSLEARN_CLIENTS.md) | Web (R3F) vs VR (Unity) split, scene hierarchy |
| [Phased Roadmap](NEXUSLEARN_ROADMAP.md) | 12-phase delivery plan (bounded Cursor prompts) |
| [Migration from SVCR](NEXUSLEARN_MIGRATION.md) | What we keep, rename, and extend |

---

## Relationship to Current Repo

The **Smart Virtual Classroom** implementation (Phases 1–7) is **NexusLearn Phase A — Foundation**:

| Already built | NexusLearn module |
|---------------|-------------------|
| FastAPI + MongoDB + Firebase auth | M1 Auth, M28 Security (partial) |
| Unity campus + portals | M2 Virtual Campus (MVP zones) |
| AI tutor chat/quiz/explain | M3 AI Tutor (subset) |
| Weak areas + progress API | M4 Digital Twin (seed) |
| Tech Lab + simulations | M8 Smart Virtual Labs (subset) |
| Web dashboard + analytics | M17 Analytics (subset) |

Everything else is **planned**, not implemented.

---

## How to Use with Cursor

**Do not** prompt: *"Build all 30 modules."*

**Do** prompt one phase at a time, e.g.:

> Implement NexusLearn Phase B — Digital Twin v1 per `docs/NEXUSLEARN_DIGITAL_TWIN.md` and `docs/NEXUSLEARN_ROADMAP.md`. Extend existing `weak_areas` and analytics. No new modules outside scope.

---

## Review Checklist (before coding)

- [ ] Product name and scope approved
- [x] Phase A (existing SVCR) tagged as foundation in README
- [ ] Phase B scope chosen (recommended: Digital Twin v1)
- [x] Phase B — Digital Twin v1 implemented
- [x] Phase C — Adaptive Learning v1 implemented
- [x] Phase D — AI Library + RAG implemented
- [x] Phase E — Coding Playground implemented
- [x] Phase F — Career & Placement implemented (MongoDB templates; PostgreSQL deferred to prod v2)
- [x] MongoDB retained for learning analytics and AI logs
- [x] All Phase 0 architecture documents complete

---

## Status

**Phase 0 (Architecture & Planning):** Complete — ready for your review.

**Phase B (Digital Twin v1):** Complete — twin API, quiz hooks, web `/twin` page, 27 backend tests passing.

**Phase C (Adaptive Learning v1):** Complete — `/adaptive/next`, knowledge graph, web widget, Unity portal highlight.

**Phase D (AI Library + RAG):** Complete — library API, RAG in AI tutor, web `/library` page, 37 backend tests passing.

**Phase E (Coding Playground):** Complete — `/code/run`, `/code/review`, Monaco web UI, twin coding_ability updates.

**Phase F (Career & Placement):** Complete — resume analyze, readiness dashboard, mock interviews, web `/career` page.

**Next step:** Phase G — Teacher / Admin / Parent dashboards. Use the Cursor prompt in [NEXUSLEARN_ROADMAP.md](NEXUSLEARN_ROADMAP.md) § Phase G.
