# Phase 3 — Smart Classroom

## Unity Setup

1. Ensure Phase 2 setup is complete
2. Run **Smart Virtual Classroom → Setup Lecture Hall (Phase 3)**
3. Start backend with seeded media:
   ```powershell
   python scripts/seed_database.py
   uvicorn app.main:app --reload
   ```
4. Play from **Bootstrap** scene → enter **Lecture Hall** portal

## Features

| Feature | Component | API |
|---------|-----------|-----|
| Whiteboard drawing | `WhiteboardController`, `WhiteboardPen` | `GET/PUT /whiteboard/{session_id}/state` |
| Slide/PDF display | `MediaDisplayController` | `GET /media?course_code=CS301` |
| Video playback | `VideoPlayer` + `MediaDisplayController` | Media `type: video` |
| Student avatar | `LocalAvatarManager`, `AvatarFactory` | `GET /users/me` (avatar_config) |
| Scene orchestration | `SmartClassroomController` | Combines all systems |

## Desktop Controls

| Input | Action |
|-------|--------|
| Mouse drag on whiteboard | Draw (click + drag) |
| On-screen buttons | Prev/next slide, play/pause video |
| M | Wrist menu (from Phase 2) |

## New Backend Endpoints

- `GET /api/v1/media?course_code=CS301&lesson_id=week_1_intro`
- `GET /api/v1/media/{media_id}`
- `GET /api/v1/whiteboard/{session_id}/state`
- `PUT /api/v1/whiteboard/{session_id}/state`
