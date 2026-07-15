# Smart Virtual Classroom — Backend (Phase 1)

FastAPI backend with clean architecture, MongoDB repositories, Firebase JWT auth, and VR session management.

## Phase 1 Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/v1/users/me` | Current user profile |
| PATCH | `/api/v1/users/me` | Update avatar/preferences |
| GET | `/api/v1/courses` | List active courses |
| GET | `/api/v1/courses/{code}` | Course detail |
| GET | `/api/v1/courses/{code}/scenes/{scene_id}` | Scene metadata |
| POST | `/api/v1/sessions` | Create VR session + JWT |
| PATCH | `/api/v1/sessions/{id}/heartbeat` | Keep session alive |
| POST | `/api/v1/sessions/{id}/end` | End session |
| GET | `/api/v1/sessions/active` | Active session stats |
| GET | `/api/v1/analytics/overview` | Dashboard metrics (Phase 6) |
| GET | `/api/v1/analytics/courses/{code}` | Course engagement + scenes |
| GET | `/api/v1/analytics/progress/me` | Student weak areas & recommendations |
| GET | `/api/v1/presence/online-count` | Cached online student count |

See also `docs/PHASE6_ANALYTICS_DASHBOARD.md` and the `web-dashboard/` Next.js app.

## Setup

### 1. Virtual environment

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

### 2. Environment

```powershell
copy .env.example .env
```

Key settings:

| Variable | Description |
|----------|-------------|
| `MONGODB_URI` | MongoDB connection string |
| `DEV_AUTH_BYPASS` | `true` for local dev without Firebase |
| `JWT_SECRET` | Secret for Unity session tokens |
| `FIREBASE_CREDENTIALS_PATH` | Path to Firebase service account JSON |

### 3. Start MongoDB

With Docker:

```powershell
cd ..\infrastructure\docker
docker compose -f docker-compose.dev.yml up -d
```

Or install [MongoDB Community](https://www.mongodb.com/try/download/community) locally.

### 4. Seed courses

```powershell
cd backend
python scripts/seed_database.py
```

Seeds **CS301**, **PH201**, **NT401** with scenes and syllabus data.

### 5. Run API

```powershell
uvicorn app.main:app --reload
```

## Local Authentication (Dev Mode)

When `DEV_AUTH_BYPASS=true` and no Firebase credentials file exists:

```http
Authorization: Bearer dev-token
```

Custom dev user:

```http
Authorization: Bearer dev:my-uid:student@school.edu:Alex Kumar
```

## Example Requests

```powershell
# Health
curl http://localhost:8000/health

# Current user
curl -H "Authorization: Bearer dev-token" http://localhost:8000/api/v1/users/me

# Create VR session
curl -X POST http://localhost:8000/api/v1/sessions `
  -H "Authorization: Bearer dev-token" `
  -H "Content-Type: application/json" `
  -d '{"course_code":"CS301","scene_id":"tech_lab","platform":"quest"}'
```

## Project Structure

```
app/
├── api/v1/           # Route handlers
├── application/      # Use cases
├── core/             # Config, security, DI
├── domain/           # Entities + repository interfaces
├── infrastructure/   # MongoDB, Firebase adapters
└── schemas/          # Pydantic DTOs
```

## Tests

```powershell
pytest -v
```

Uses in-memory MongoDB (mongomock) — no Docker required for tests.

**19 tests** across Phases 1–7 (run `pytest -v`).

## Production Firebase Auth

1. Create a Firebase project
2. Download service account JSON to `backend/firebase-credentials.json`
3. Set `DEV_AUTH_BYPASS=false`
4. Unity/web clients send Firebase ID tokens as `Authorization: Bearer <token>`
