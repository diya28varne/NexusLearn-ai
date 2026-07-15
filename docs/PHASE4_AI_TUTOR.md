# Phase 4 — AI Tutor

## Backend

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/ai/chat` | Text tutoring with context |
| POST | `/api/v1/ai/speech` | Voice tutoring (form: transcript, session_id, context_json) |
| POST | `/api/v1/ai/explain-object` | 3D object explanations |
| POST | `/api/v1/ai/generate-quiz` | Auto-generate quiz |
| POST | `/api/v1/quizzes/{quiz_id}/submit` | Submit answers, update weak areas |

### LLM Configuration

```env
DEV_AI_MOCK=true          # Uses mock tutor (no API key needed)
LLM_PROVIDER=openai       # openai | ollama | mock
LLM_API_KEY=sk-...        # Required when DEV_AI_MOCK=false
LLM_MODEL=gpt-4o-mini
OLLAMA_BASE_URL=http://localhost:11434
```

Mock mode provides intelligent template responses for BST topics, quizzes, and object explanations.

### Run

```powershell
cd backend
python scripts/seed_database.py
uvicorn app.main:app --reload
pytest tests/integration/test_api_phase4_ai.py -v
```

## Unity

### Setup

1. Complete Phase 2 + Phase 3 setup
2. **Smart Virtual Classroom → Setup AI Tutor UI (Phase 4)**
3. Play from Bootstrap scene

### Controls

| Key / UI | Action |
|----------|--------|
| **T** | Toggle AI tutor panel |
| **Send** | Text chat with tutor |
| **Voice** | Record mic → `/ai/speech` |
| **Quiz** | Generate & take AI quiz |

### Architecture

```
AITutorPanelController → IAITutorService → RestApiClient → FastAPI
QuizUIController       → generate-quiz + submit
VoiceInputController   → /ai/speech (multipart form)
```

Personalization uses `weak_areas` from prior quiz results stored in MongoDB.

## Next Phase

Phase 5 — Interactive Learning: Tech Lab 3D objects with AI explanations.
