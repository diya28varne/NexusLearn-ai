# Phase B — Digital Twin v1

## Summary

NexusLearn Phase B introduces the **Student Digital Twin** — a living learner model that updates after quizzes and powers the web dashboard.

## Backend

### Collections

| Collection | Purpose |
|------------|---------|
| `digital_twins` | Current twin state per user/course |
| `twin_snapshots` | Daily knowledge score history |
| `twin_events` | Event log (QuizSubmitted, CareerGoalSet) |

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/twin/me?course_code=` | Full twin profile |
| GET | `/api/v1/twin/me/history?days=30` | Learning curve snapshots |
| GET | `/api/v1/twin/me/topics` | Topic mastery map |
| POST | `/api/v1/twin/me/goal` | Set career goal |

### Integration

- **Quiz submit** → `TwinService.apply_quiz_result()` updates topic mastery + dimensions
- **Progress API** → reads twin topic mastery when available (falls back to `weak_areas`)

### Migration

```bash
cd backend
python scripts/migrate_weak_areas_to_twins.py
```

Re-run seed to get demo twin data:

```bash
python scripts/seed_database.py
```

## Web Dashboard

- New page: **http://localhost:3000/twin**
- Shows knowledge score, dimensions, topic mastery, learning curve

## Tests

```bash
cd backend
pytest tests/integration/test_api_phase_b_twin.py -v
```

## Next Phase

Phase C — Adaptive Learning Engine (`docs/NEXUSLEARN_ADAPTIVE_ENGINE.md`)
