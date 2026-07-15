# Phase C — Adaptive Learning v1

## Summary

Rule-based adaptive engine that picks the **next best learning activity** per student using Digital Twin mastery, knowledge graph prerequisites, and inferred learning style.

## Backend

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/adaptive/next?course_code=&minutes_available=` | Primary recommendation + 2 alternates |
| GET | `/api/v1/adaptive/path?course_code=` | Full syllabus path with locked/available/completed status |
| POST | `/api/v1/adaptive/feedback` | Log accepted/skipped recommendation |

### Knowledge Graph

Collection `knowledge_nodes` — 7 nodes for CS301 (lessons, labs, revision).

Seed:

```bash
cd backend
.venv\Scripts\python scripts/seed_database.py
```

### Scoring (Phase C1 + C2)

```
score = (1 - mastery) × urgency × style_match × forgetting_pressure
```

- Weak topics get higher urgency
- Learning style inferred from twin signals and persisted on twin
- Prerequisites require mastery ≥ 0.7 on prior nodes

## Web Dashboard

Home page shows **Your Next Step** widget (`AdaptiveNextWidget`) above course environments.

## Unity VR

- `IAdaptiveService` + `AdaptivePortalHighlighter` highlights recommended portal
- `WristMenuController` shows "Next: …" when `adaptiveText` is wired in the Inspector

## Tests

```bash
cd backend
.venv\Scripts\python -m pytest tests/integration/test_api_phase_c_adaptive.py -v
```

## Next Phase

Phase D — AI Library + Knowledge Graph UI (`docs/NEXUSLEARN_ROADMAP.md`)
