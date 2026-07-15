# Software Architecture

## 1. Executive Summary

The **AI-Powered Smart Virtual Classroom** is a multi-tier platform combining a Unity 6 VR client, a FastAPI backend, an AI orchestration layer, and dual persistence (MongoDB + Firebase). The design follows **Clean Architecture** with strict separation of concerns, dependency inversion, and reusable domain modules.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT LAYER                                       │
├──────────────────────────┬──────────────────────────────────────────────────┤
│   Unity 6 VR Client      │   Web Dashboard (VirtualCampus AI)               │
│   XR Interaction Toolkit │   Course tabs, analytics, session launcher       │
└────────────┬─────────────┴──────────────────────┬───────────────────────────┘
             │ REST / WebSocket                    │ REST
             ▼                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        API GATEWAY (FastAPI)                                 │
│   Auth middleware │ Rate limiting │ CORS │ Request validation │ Logging    │
└────────────┬────────────────────────────────────────────────────────────────┘
             │
    ┌────────┴────────┬─────────────────┬──────────────────┐
    ▼                 ▼                 ▼                  ▼
┌─────────┐   ┌──────────────┐   ┌─────────────┐   ┌──────────────┐
│ Domain  │   │ Application  │   │ AI Service  │   │ Realtime     │
│ Services│   │ Use Cases    │   │ Orchestrator│   │ (Firebase)   │
└────┬────┘   └──────┬───────┘   └──────┬──────┘   └──────┬───────┘
     │               │                  │                  │
     └───────────────┴──────────────────┴──────────────────┘
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
       ┌─────────────┐                 ┌─────────────┐
       │  MongoDB    │                 │  Firebase   │
       │  (Primary)  │                 │  Auth + RT  │
       └─────────────┘                 └─────────────┘
```

---

## 2. Architectural Principles

| Principle | Application |
|-----------|-------------|
| **Clean Architecture** | Domain at center; infrastructure implements interfaces |
| **SOLID** | Single-responsibility services, interface-based repos, DI |
| **CQRS-lite** | Read-optimized analytics queries separate from write paths |
| **Event-driven** | Session events, quiz completion, AI interactions emit domain events |
| **Provider abstraction** | LLM, storage, and auth swappable via interfaces |
| **Fail-safe AI** | Timeouts, fallbacks, cached responses for offline scenarios |

---

## 3. Layer Breakdown

### 3.1 Unity VR Client (`unity/`)

```
Presentation  → XR rig, UI canvases, scene controllers
Application   → Use-case facades (EnterLab, AskTutor, SubmitQuiz)
Domain        → Models (StudentProfile, LessonContext, QuizQuestion)
Infrastructure→ REST client, WebSocket, Firebase SDK, audio I/O
```

**Key responsibilities:**
- First-person locomotion (continuous + teleport)
- XR grab/interact with educational objects
- Whiteboard & media rendering (PDF via plugin, VideoPlayer)
- Avatar sync (Photon/FishNet or Firebase Realtime — Phase 2)
- Voice capture → backend STT → AI → TTS playback

### 3.2 FastAPI Backend (`backend/`)

```
app/
├── api/              # Route handlers (thin)
├── core/             # Config, security, dependencies
├── domain/           # Entities, value objects, domain services
├── application/      # Use cases / command handlers
├── infrastructure/   # MongoDB repos, Firebase adapters, LLM clients
└── schemas/          # Pydantic DTOs (API contracts)
```

**Middleware stack:**
1. CORS
2. JWT / Firebase token validation
3. Request ID + structured logging
4. Rate limiting (AI endpoints)

### 3.3 AI Services (`ai-services/`)

Decoupled from HTTP for independent scaling:

```
ai-services/
├── orchestrator/     # Prompt assembly, context injection
├── providers/        # OpenAI, Gemini, Ollama/Llama adapters
├── rag/              # Optional vector retrieval (lesson embeddings)
├── quiz_generator/   # Post-lesson quiz synthesis
└── prompts/          # Versioned prompt templates (YAML)
```

**Context pipeline for AI Tutor:**
1. Load student profile + weak topics from MongoDB
2. Inject current scene/object/lesson context from Unity
3. Append recent conversation window (last N turns)
4. Route to configured LLM provider
5. Log latency, tokens, response to `ai_interaction_logs`

### 3.4 Web Dashboard (`web-dashboard/`)

Companion UI matching the VirtualCampus AI dashboard:
- Course selection (CS301, PH201, NT401)
- Environment cards → deep link / session token for Unity
- Live metrics: students online, active sessions, AI query stats

---

## 4. Data Flow Diagrams

### 4.1 Enter Virtual Lab

```mermaid
sequenceDiagram
    participant U as Unity Client
    participant API as FastAPI
    participant FB as Firebase
    participant DB as MongoDB

    U->>API: POST /sessions {courseId, sceneId}
    API->>DB: Create session record
    API->>FB: Update presence / room state
    API-->>U: {sessionToken, sceneConfig}
    U->>U: Load scene async
    U->>FB: Subscribe to room events
```

### 4.2 AI Tutor Interaction

```mermaid
sequenceDiagram
    participant U as Unity Client
    participant API as FastAPI
    participant AI as AI Orchestrator
    participant DB as MongoDB

    U->>API: POST /ai/chat {message, context}
    API->>DB: Fetch student history + weak areas
    API->>AI: Build prompt with context
    AI->>AI: LLM inference
    AI-->>API: Response + metadata
    API->>DB: Log interaction
    API-->>U: {reply, suggestedActions}
    opt Voice mode
        U->>API: POST /ai/speech (audio)
        API-->>U: {transcript, reply, audioUrl}
    end
```

### 4.3 Interactive Object → AI Explanation

```mermaid
sequenceDiagram
    participant O as 3D Object
    participant IC as InteractionController
    participant API as FastAPI
    participant AI as AI Orchestrator

    O->>IC: OnXRSelect / Hover
    IC->>API: POST /ai/explain-object {objectId, sceneId}
    API->>AI: Object metadata + student level
    AI-->>API: Tailored explanation
    API-->>IC: {explanation, animationTrigger}
    IC->>O: Play animation + show UI panel
```

---

## 5. Security Architecture

| Concern | Strategy |
|---------|----------|
| Authentication | Firebase Auth (JWT) validated on every API call |
| Authorization | Role-based: `student`, `instructor`, `admin` |
| Session tokens | Short-lived Unity session JWT scoped to scene |
| API keys | Server-side only; never embedded in Unity builds |
| Data privacy | Student PII encrypted at rest; GDPR export endpoint |
| Rate limiting | AI endpoints: 30 req/min per user |

---

## 6. Scalability & Resilience

- **Horizontal scaling:** Stateless FastAPI behind load balancer
- **MongoDB:** Replica set; sharding by `tenantId` if multi-institution
- **AI queue:** Celery/Redis for async quiz generation under load
- **Caching:** Redis for hot analytics aggregates (online count, AI stats)
- **CDN:** Static media (PDFs, videos) served from object storage

---

## 7. Integration Points

| Integration | Protocol | Purpose |
|-------------|----------|---------|
| Unity ↔ Backend | HTTPS REST | CRUD, AI, analytics |
| Unity ↔ Firebase | SDK | Presence, optional realtime sync |
| Backend ↔ MongoDB | Motor (async) | Primary persistence |
| Backend ↔ LLM | HTTPS | Chat, quiz gen, explanations |
| Web ↔ Backend | HTTPS REST | Dashboard metrics |
| Unity ↔ TTS/STT | REST or native | Voice tutor mode |

---

## 8. Configuration Management

Environment-specific config via `.env`:

```env
MONGODB_URI=mongodb://localhost:27017/smart_classroom
FIREBASE_PROJECT_ID=virtual-campus-ai
LLM_PROVIDER=openai          # openai | gemini | ollama
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
REDIS_URL=redis://localhost:6379
JWT_SECRET=...
CORS_ORIGINS=http://localhost:3000,https://dashboard.virtualcampus.ai
```

Unity uses `ScriptableObject` config assets excluded from VCS; secrets injected at build time via CI.

---

## 9. Observability

- **Logging:** Structured JSON (request_id, user_id, latency_ms)
- **Metrics:** Prometheus — AI latency, session count, error rates
- **Tracing:** OpenTelemetry across API → AI service
- **Alerts:** AI p95 > 8s, MongoDB connection failures

---

## 10. Technology Decision Record (Summary)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| VR Framework | Unity 6 + XRI | Industry standard, Quest/PC support |
| Backend | FastAPI | Async, OpenAPI auto-gen, Python AI ecosystem |
| Primary DB | MongoDB | Flexible schema for learning analytics |
| Realtime | Firebase | Auth + presence out of the box |
| LLM | Provider-agnostic | Swap OpenAI/Gemini/Llama without code changes |
