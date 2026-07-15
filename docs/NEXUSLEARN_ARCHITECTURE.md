# NexusLearn AI — System Architecture

## 1. Style: Modular Monolith → Microservices

**Phase A–C:** Single FastAPI deployable with **bounded contexts** (folders + interfaces).  
**Phase J+:** Extract hot paths to services without rewriting domain logic.

```
                    ┌─────────────────────────────────────────┐
                    │           Clients                        │
                    ├──────────────┬──────────────────────────┤
                    │ Unity VR     │ React Web (R3F Campus)    │
                    │ (immersive)  │ + shadcn dashboards       │
                    └──────┬───────┴────────────┬─────────────┘
                           │ REST / WS           │
                           ▼                     ▼
                    ┌─────────────────────────────────────────┐
                    │         API Gateway (FastAPI)            │
                    │  Auth │ RBAC │ Rate limit │ OpenAPI      │
                    └────────────┬────────────────────────────┘
                                 │
     ┌───────────────────────────┼───────────────────────────┐
     │                           │                           │
     ▼                           ▼                           ▼
┌─────────────┐          ┌─────────────┐          ┌─────────────────┐
│  Identity   │          │  Learning   │          │  Intelligence   │
│  Context    │          │  Context    │          │  Context        │
├─────────────┤          ├─────────────┤          ├─────────────────┤
│ Users       │          │ Courses     │          │ AI Orchestrator │
│ Roles       │          │ Sessions    │          │ RAG Pipeline    │
│ OAuth       │          │ Labs        │          │ Twin Updater    │
│ Audit       │          │ Media       │          │ Adaptive Engine │
└──────┬──────┘          └──────┬──────┘          │ Recommendations │
       │                        │                 └────────┬────────┘
       │                        │                          │
       └────────────────────────┼──────────────────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              ▼                 ▼                 ▼
       ┌────────────┐    ┌────────────┐    ┌──────────────┐
       │ PostgreSQL │    │  MongoDB   │    │ Redis        │
       │ (OLTP)     │    │ (events/   │    │ cache/queue  │
       │            │    │  analytics)│    │              │
       └────────────┘    └────────────┘    └──────────────┘
                                │
                         ┌──────┴──────┐
                         ▼             ▼
                  ┌──────────┐  ┌──────────┐
                  │ ChromaDB │  │ Firebase │
                  │ (vectors)│  │ Auth+RT  │
                  └──────────┘  └──────────┘
```

---

## 2. Bounded Contexts (Clean Architecture)

Each context follows:

```
domain/          entities, value objects, repository interfaces
application/     use cases, command/query handlers
infrastructure/  Mongo/Postgres/FAISS adapters
api/             thin route handlers
```

| Context | Responsibility | Extract later? |
|---------|----------------|----------------|
| **identity** | Auth, RBAC, profiles | Low |
| **campus** | Scenes, sessions, presence | Medium |
| **classroom** | Whiteboard, media, lectures | Medium |
| **labs** | Interactive objects, simulations | Medium |
| **tutor** | Chat, voice, explain, quiz gen | **High** (GPU/LLM) |
| **twin** | Digital twin CRUD, snapshots | **High** |
| **adaptive** | Next-step engine, forgetting curve | **High** |
| **career** | Resume, mock interview, readiness | Medium |
| **analytics** | Rollups, dashboards | Medium |
| **content** | Library RAG, knowledge graph | **High** |

---

## 3. Event-Driven Twin Updates

Domain events (internal bus → Celery workers):

| Event | Producer | Consumer |
|-------|----------|----------|
| `QuizSubmitted` | tutor | twin, adaptive, analytics |
| `ObjectExplained` | labs | twin, tutor logs |
| `SessionEnded` | campus | twin (focus), analytics |
| `CodeSubmitted` | playground | twin (coding ability) |
| `MockInterviewCompleted` | career | twin, placement engine |

---

## 4. AI Service Architecture

```
Request → Context Builder (twin + syllabus + RAG chunks)
        → Prompt Template Registry (versioned)
        → Provider Router (OpenAI / Gemini / Ollama)
        → Safety filter
        → Response + structured actions (quiz, diagram, next lesson)
        → Log + twin delta
```

**RAG pipeline (M14):** Ingest → chunk → embed → ChromaDB → retrieve on query.

---

## 5. Security Architecture

| Layer | Control |
|-------|---------|
| Transport | TLS 1.2+ |
| AuthN | Firebase JWT + optional OAuth |
| AuthZ | RBAC: student \| teacher \| admin \| parent (read-only) |
| API | Rate limits on `/ai/*`, `/interview/*` |
| Data | PII in PostgreSQL; encrypt secrets via vault |
| Audit | Admin actions → `audit_logs` collection |
| Clients | No LLM keys in Unity builds |

---

## 6. Deployment Architecture

| Env | Components |
|-----|------------|
| Local | Docker Compose: API, Mongo, Redis, Postgres, Chroma (optional) |
| Staging | Single VM or Cloud Run + Atlas Mongo + managed Postgres |
| Production | K8s: API replicas, Celery workers, Redis, CDN for web static |

Existing Phase 7 assets (`docker-compose.prod.yml`, K8s manifests, GitHub Actions) extend to Postgres + Celery.

---

## 7. DDD Aggregates (Core)

| Aggregate | Root entity | Invariants |
|-----------|-------------|------------|
| StudentProfile | User | One twin per course enrollment |
| DigitalTwin | TwinSnapshot | Scores 0–1; updated_at monotonic |
| LearningSession | Session | Max capacity per scene |
| QuizAttempt | QuizResult | One active attempt per quiz instance |
| PlacementProfile | ReadinessReport | Company template immutable version |

---

## 8. Principles (SOLID + DDD)

- **S:** One use case class per command (`UpdateTwinFromQuiz`, `RecommendNextLesson`)
- **O:** New LLM provider = new adapter, no orchestrator edit
- **L:** Repository interfaces swappable (Mongo → Postgres for users)
- **I:** Small interfaces (`TwinReader`, `TwinWriter`)
- **D:** API depends on use cases, not Motor/Firebase directly
