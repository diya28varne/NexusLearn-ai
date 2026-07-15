# VirtualCampus AI — Web Dashboard

Next.js instructor/student dashboard for the Smart Virtual Classroom platform.

## Features

- **Live metrics** — students online, active sessions, labs, AI query stats
- **Course tabs** — CS301, PH201, NT401 environment cards
- **Enter →** — creates a VR session via `POST /sessions` for Unity
- **AI Analytics** — 24h query volume and latency chart
- **My Progress** — weak areas and revision recommendations

## Setup

```powershell
cd web-dashboard
copy .env.example .env.local
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Ensure the backend is running with `DEV_AUTH_BYPASS=true`:

```powershell
cd backend
uvicorn app.main:app --reload
python scripts/seed_database.py   # includes demo analytics data
```

## Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000/api/v1` | FastAPI base URL |
| `NEXT_PUBLIC_AUTH_TOKEN` | `dev-token` | Bearer token (dev bypass) |

## Pages

| Route | Description |
|-------|-------------|
| `/` | Main dashboard with metrics + scene cards |
| `/analytics` | AI performance time series |
| `/progress` | Student weak areas and recommendations |

See `docs/PHASE6_ANALYTICS_DASHBOARD.md` for full Phase 6 documentation.
