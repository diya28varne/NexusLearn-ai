# Smart Virtual Classroom (VirtualCampus AI)

Production-quality web application — 3D campus, AI tutor (Claude), interactive labs, live classroom, and analytics.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + Vite + TypeScript + Tailwind + shadcn-style UI |
| 3D Campus | Three.js + @react-three/fiber + @react-three/drei |
| AI Tutor | Anthropic Claude (streaming SSE) |
| Backend | FastAPI + WebSocket |
| Database | MongoDB (pymongo) |
| Auth | Firebase Auth (+ dev bypass) |

## Quick Start

### Backend (port 8000)

```powershell
cd smart-virtual-classroom/backend
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend (port 5173)

```powershell
cd smart-virtual-classroom/frontend
copy .env.example .env
npm install
npm run dev
```

Open http://localhost:5173 → click **Dev Login** (no Firebase required).

Set `ANTHROPIC_API_KEY` in backend `.env` for live Claude responses (mock tutor works without it).

## Features

- **3D Campus** — Tron-style grid, 4 glowing buildings, particles, minimap
- **AI Tutor** — Streaming chat, voice in/out, markdown + code highlighting, quiz & notes
- **Virtual Labs** — Sorting, Binary Tree, Network Packet, Logic Gates
- **Analytics** — Radar chart, activity heatmap, recommendations, quiz history
- **Live Classroom** — Shared whiteboard, Q&A, raise hand (WebSocket)
- **Extras** — Focus mode, dark/light theme, study notes PDF export

## Deploy

- **Frontend:** `npm run build` → deploy `dist/` to Vercel
- **Backend:** Railway with `uvicorn main:app --host 0.0.0.0 --port $PORT`

## Folder Structure

```
smart-virtual-classroom/
├── frontend/     # Vite React app
└── backend/      # FastAPI API + WebSocket
```
