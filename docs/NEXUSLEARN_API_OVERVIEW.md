# NexusLearn AI — API Overview

Base URL: `https://api.nexuslearn.ai/api/v1` (staging/local: `http://localhost:8000/api/v1`)

**Existing SVCR endpoints remain.** New domains added as prefixed routers.

---

## API Domains

| Domain | Prefix | Status |
|--------|--------|--------|
| Identity | `/users`, `/auth` | ✅ Partial |
| Campus | `/courses`, `/sessions`, `/presence` | ✅ Partial |
| Classroom | `/whiteboard`, `/media` | ✅ Partial |
| Labs | `/objects`, `/simulations` | ✅ Partial |
| Tutor | `/ai`, `/quizzes` | ✅ Partial |
| Analytics | `/analytics` | ✅ Partial |
| **Twin** | `/twin` | ✅ Phase B |
| **Adaptive** | `/adaptive` | ✅ Phase C |
| **Library** | `/library` | ✅ Phase D |
| **Playground** | `/code` | ✅ Phase E |
| **Career** | `/career`, `/interviews` | ✅ Phase F |
| **Teacher** | `/teacher` | ⬜ Phase G |
| **Admin** | `/admin` | ⬜ Phase G |
| **Gamification** | `/xp` | ⬜ Phase H |

---

## New Endpoints (Planned)

### Twin (Phase B)

```
GET    /twin/me?course_code=
GET    /twin/me/history?days=30
GET    /twin/me/topics
PATCH  /twin/me/goal
```

### Adaptive (Phase C)

```
GET    /adaptive/next?course_code=&minutes_available=30
GET    /adaptive/path?course_code=          # full semester view
POST   /adaptive/feedback                 # student accepted/skipped
```

### Library RAG (Phase D)

```
POST   /library/upload
GET    /library/documents?course_code=
POST   /library/{id}/summarize
POST   /library/{id}/flashcards
GET    /library/search?q=
```

### Coding Playground (Phase E)

```
POST   /code/run
POST   /code/review              # AI code review
GET    /code/submissions/me
```

### Career & Placement (Phase F)

```
POST   /career/resume/analyze
GET    /career/readiness?company=google
POST   /interviews/mock/start
POST   /interviews/mock/{id}/complete
GET    /interviews/mock/{id}/feedback
```

### Teacher (Phase G)

```
GET    /teacher/classes/{id}/heatmap
GET    /teacher/classes/{id}/weak-topics
POST   /teacher/assignments
```

---

## WebSocket Channels (Phase J)

```
WS /ws/presence          # dashboard live count (exists as REST cache)
WS /ws/collab/{room_id}  # multiplayer labs
WS /ws/twin/{user_id}    # optional live twin updates
```

---

## Error Contract (unchanged)

Standard envelope: `{ success, data, error, meta }`  
See existing `API_SPECIFICATION.md` for error codes.

---

## Versioning

- v1: current monolith
- v2: optional when career service splits (header `Accept-Version: 2`)
