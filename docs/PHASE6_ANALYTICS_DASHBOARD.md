# Phase 6 — Analytics & Web Dashboard

Phase 6 delivers **progress tracking**, **live campus metrics**, and the **VirtualCampus AI web dashboard** for instructors and students.

## Backend

### New endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/analytics/overview` | Dashboard metric cards |
| `GET` | `/api/v1/analytics/ai/performance?hours=24` | AI query/latency time series |
| `GET` | `/api/v1/analytics/courses/{course_code}` | Course scenes + engagement |
| `GET` | `/api/v1/analytics/progress/me?course_code=` | Weak areas + recommendations |
| `GET` | `/api/v1/presence/online-count` | Cached online student count (30s TTL) |

### Example overview response

```json
{
  "students_online": 247,
  "students_online_delta": 12,
  "active_sessions": 18,
  "labs_running": 3,
  "ai_queries_today": 1200,
  "ai_avg_latency_seconds": 4.8
}
```

### Architecture

- **MongoDB** — live counts from `users.last_active_at`, `sessions`, `ai_interaction_logs`
- **analytics_daily** — pre-aggregated rollups (seeded for demo deltas)
- **In-process cache** — 30s TTL for `/presence/online-count` (Redis optional in Phase 7)

### Run & test

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python scripts/seed_database.py
pytest tests/integration/test_api_phase6_analytics.py -v
uvicorn app.main:app --reload
```

## Web Dashboard (`web-dashboard/`)

Next.js 14 + Tailwind CSS dark theme matching VirtualCampus AI.

### Setup

```powershell
cd web-dashboard
copy .env.example .env.local
npm install
npm run dev
```

Open **http://localhost:3000**

### Pages

| Route | Purpose |
|-------|---------|
| `/` | Metrics panel, course tabs, scene cards, **Enter →** session launcher |
| `/analytics` | AI performance bar chart (24h) |
| `/progress` | Weak areas, quiz history, revision recommendations |

### Enter → flow

1. User clicks **Enter →** on a scene card
2. Dashboard calls `POST /api/v1/sessions` with `course_code` + `scene_id`
3. Response includes `unity_scene_name` and `session_token`
4. Student opens Unity **Bootstrap** scene — session is already in MongoDB

Metrics auto-refresh every 30 seconds on the dashboard.

## Seed data

`python scripts/seed_database.py` now also seeds:

- `analytics_daily` (yesterday + today peaks)
- Sample `weak_areas` for dev user
- Sample `ai_interaction_logs` (hourly CS301 entries)
- Demo `quiz_results`

## Next phase

**Phase 7** — Hardening & deployment: Quest profiling, load testing, Docker prod images, CI/CD (`docs/DEVELOPMENT_ROADMAP.md`).
