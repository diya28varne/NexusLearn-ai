# Development Roadmap

## Timeline Overview

| Phase | Duration | Focus | Deliverable |
|-------|----------|-------|-------------|
| **Phase 0** | Week 1 | Architecture & scaffold | Docs, repo structure, CI skeleton |
| **Phase 1** | Weeks 2–4 | Backend foundation | Auth, courses, sessions API |
| **Phase 2** | Weeks 5–8 | Unity campus core | Bootstrap, Main Tower, locomotion |
| **Phase 3** | Weeks 9–12 | Smart classroom | Whiteboard, media, avatars |
| **Phase 4** | Weeks 13–16 | AI tutor | LLM integration, voice, quizzes |
| **Phase 5** | Weeks 17–20 | Interactive labs | 3D objects, simulations, AI explain |
| **Phase 6** | Weeks 21–24 | Analytics & dashboard | Progress tracking, web UI |
| **Phase 7** | Weeks 25–26 | Hardening & deploy | QA, perf, production release |

**Total estimated duration:** ~6 months (adjustable for team size)

---

## Phase 0 — Architecture & Scaffold (Week 1) ✅ Current

### Goals
- Finalize architecture documents
- Create monorepo folder structure
- Set up Git, linting, and CI templates
- Define OpenAPI contract

### Tasks
- [x] ARCHITECTURE.md
- [x] DATABASE_SCHEMA.md
- [x] API_SPECIFICATION.md
- [x] UNITY_SCENE_HIERARCHY.md
- [x] DEVELOPMENT_ROADMAP.md
- [ ] Initialize Unity 6 project with XRI packages
- [ ] FastAPI project skeleton with health endpoint
- [ ] Docker Compose (MongoDB, Redis)
- [ ] `.env.example` files

### Exit Criteria
- All docs reviewed and approved
- Empty projects build without errors
- CI pipeline runs lint checks

---

## Phase 1 — Backend Foundation (Weeks 2–4)

### Goals
- Production-ready FastAPI core with clean architecture
- Firebase Auth integration
- MongoDB repositories for users, courses, sessions

### Tasks
| ID | Task | Priority |
|----|------|----------|
| B1.1 | Project structure: domain, application, infrastructure layers | P0 |
| B1.2 | Firebase JWT middleware | P0 |
| B1.3 | User CRUD + `/users/me` | P0 |
| B1.4 | Courses & scenes endpoints | P0 |
| B1.5 | Session create/heartbeat/end | P0 |
| B1.6 | MongoDB connection + indexes | P0 |
| B1.7 | Seed script (CS301, PH201, NT401) | P1 |
| B1.8 | Unit tests (pytest) for core services | P1 |
| B1.9 | OpenAPI export to `shared/openapi/` | P2 |

### Exit Criteria
- Postman/Insomnia collection passes all Phase 1 endpoints
- 80%+ test coverage on domain services

---

## Phase 2 — Unity Campus Core (Weeks 5–8)

### Goals
- Playable VR campus hub with scene transitions
- REST client connected to backend
- First-person locomotion on Quest and PC

### Tasks
| ID | Task | Priority |
|----|------|----------|
| U2.1 | Unity project + URP + XRI setup | P0 |
| U2.2 | GameBootstrap + ServiceLocator (DI) | P0 |
| U2.3 | RestApiClient with auth header injection | P0 |
| U2.4 | Bootstrap scene + loading flow | P0 |
| U2.5 | Main Tower greybox environment | P0 |
| U2.6 | Portal system (additive scene load) | P0 |
| U2.7 | Continuous move + teleport locomotion | P0 |
| U2.8 | Wrist menu UI (course/scene select) | P1 |
| U2.9 | Session token handshake on scene enter | P0 |
| U2.10 | Addressables setup for scenes | P1 |

### Exit Criteria
- User can enter VR, walk Main Tower, portal to empty Lecture Hall scene
- Session created in MongoDB on lab entry

---

## Phase 3 — Smart Classroom (Weeks 9–12)

### Goals
- Functional lecture hall with whiteboard and media
- Basic avatar representation

### Tasks
| ID | Task | Priority |
|----|------|----------|
| U3.1 | Lecture Hall environment art pass | P0 |
| U3.2 | Whiteboard drawing + stroke sync API | P0 |
| U3.3 | PDF viewer integration | P1 |
| U3.4 | Video player on projector screen | P1 |
| U3.5 | Slide controller (next/prev) | P1 |
| U3.6 | Local avatar + customization | P1 |
| U3.7 | Remote avatar placeholders (Firebase presence) | P2 |
| U3.8 | Media assets API + StreamingAssets fallback | P1 |

### Exit Criteria
- Instructor can display PDF on screen; student sees whiteboard strokes
- Avatar reflects user profile from backend

---

## Phase 4 — AI Tutor (Weeks 13–16)

### Goals
- Context-aware AI chat in VR
- Voice input/output
- Automatic quiz generation

### Tasks
| ID | Task | Priority |
|----|------|----------|
| A4.1 | AI orchestrator service (provider abstraction) | P0 |
| A4.2 | Prompt templates with student context injection | P0 |
| A4.3 | `/ai/chat` endpoint + logging | P0 |
| A4.4 | Weak area retrieval for personalization | P0 |
| A4.5 | Unity AITutorPanel (text chat UI) | P0 |
| A4.6 | Voice capture → STT → chat → TTS pipeline | P1 |
| A4.7 | `/ai/generate-quiz` + QuizUIController | P0 |
| A4.8 | Quiz submit + weak area update | P0 |
| A4.9 | Rate limiting + timeout fallbacks | P1 |
| A4.10 | Llama 3 / Gemini / OpenAI provider configs | P1 |

### Exit Criteria
- Student asks question in VR; receives personalized reply in < 6s p95
- Post-lesson quiz generated and scored; weak topics stored

---

## Phase 5 — Interactive Learning (Weeks 17–20)

### Goals
- Tech Lab with clickable educational objects
- Animations and simple simulations
- Object interaction triggers AI explanations

### Tasks
| ID | Task | Priority |
|----|------|----------|
| U5.1 | Tech Lab environment | P0 |
| U5.2 | EducationalObject base class + XRI | P0 |
| U5.3 | Object metadata preload from API | P0 |
| U5.4 | `/ai/explain-object` integration | P0 |
| U5.5 | Highlight + animation on select | P1 |
| U5.6 | Circuit simulation mini-demo | P2 |
| U5.7 | Library book interactables | P1 |
| U5.8 | SimulationController framework | P2 |

### Exit Criteria
- 5+ interactive objects in Tech Lab with AI explanations
- Animations trigger on interaction

---

## Phase 6 — Analytics & Web Dashboard (Weeks 21–24)

### Goals
- Progress tracking and revision recommendations
- VirtualCampus AI web dashboard (matching design mockup)

### Tasks
| ID | Task | Priority |
|----|------|----------|
| W6.1 | Analytics aggregation jobs (daily rollups) | P0 |
| W6.2 | `/analytics/overview` endpoint | P0 |
| W6.3 | Firebase presence → online count | P0 |
| W6.4 | Web dashboard: course tabs, scene cards | P0 |
| W6.5 | Dashboard metrics cards (online, sessions, AI) | P0 |
| W6.6 | "Enter →" button → Unity deep link / session | P1 |
| W6.7 | Student progress page (weak areas, recommendations) | P1 |
| W6.8 | Redis caching for hot metrics | P2 |

### Exit Criteria
- Dashboard shows live metrics matching API
- Student sees revision recommendations after quizzes

---

## Phase 7 — Hardening & Deployment (Weeks 25–26)

### Goals
- Production deployment
- Performance optimization
- Security audit

### Tasks
| ID | Task | Priority |
|----|------|----------|
| D7.1 | Quest build profiling + optimization | P0 |
| D7.2 | Load testing (API + AI endpoints) | P0 |
| D7.3 | Security review (JWT, secrets, CORS) | P0 |
| D7.4 | Docker production images | P0 |
| D7.5 | Kubernetes / cloud deploy manifests | P1 |
| D7.6 | Monitoring dashboards (Grafana) | P1 |
| D7.7 | User acceptance testing | P0 |
| D7.8 | Final README + runbooks | P0 |

### Exit Criteria
- Stable Quest build at 72 FPS in Tech Lab
- API deployed to staging with CI/CD
- Documentation complete for handoff

---

## Risk Register

| Risk | Impact | Mitigation |
|------|--------|------------|
| LLM latency > 8s | Poor UX | Streaming responses, cached FAQs, edge TTS |
| VR motion sickness | User drop-off | Teleport default, comfort vignette |
| MongoDB schema drift | Data bugs | Migration scripts, integration tests |
| Quest thermal throttling | FPS drops | LOD, occlusion culling, asset budgets |
| Firebase quota limits | Presence failures | Redis fallback for counts |

---

## Team Roles (Recommended)

| Role | Count | Phases |
|------|-------|--------|
| Unity VR Developer | 2 | 2–5, 7 |
| Backend Engineer | 1–2 | 1, 4, 6, 7 |
| AI/ML Engineer | 1 | 4 |
| Frontend Engineer | 1 | 6 |
| 3D Artist | 1 | 2–5 |
| QA / DevOps | 1 | 7 |

---

## Next Immediate Steps

1. **Approve architecture documents** (this deliverable)
2. **Phase 1 kickoff:** Scaffold FastAPI with MongoDB + Firebase auth
3. **Parallel:** Initialize Unity 6 project with XRI and Bootstrap scene
4. **Set up Docker Compose** for local MongoDB + Redis

Once approved, implementation begins with Phase 1 backend and Phase 2 Unity in parallel.
