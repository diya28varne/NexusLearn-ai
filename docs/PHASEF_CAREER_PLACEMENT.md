# Phase F — Career & Placement

**Status:** Complete  
**Depends on:** Phase B (Digital Twin), Phase C (Adaptive), Phase E (Coding Playground)

## Goal

Resume scoring, company-specific placement readiness percentages, and text-based mock interviews that update twin dimensions `communication_skills` and `interview_readiness`.

## Backend

### Collections (MongoDB)

| Collection | Purpose |
|------------|---------|
| `placement_company_templates` | Company rubrics (Google, Microsoft, Amazon, Meta, Adobe) |
| `resume_analyses` | Resume ATS scores and gap analysis history |
| `mock_interviews` | In-progress and completed mock sessions |
| `placement_readiness` | Cached readiness dashboard snapshots |

> PostgreSQL templates are planned for production v2; Phase F uses MongoDB for consistency with Phases B–E.

### API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/career/resume/analyze` | ATS-style resume analysis |
| GET | `/api/v1/career/readiness?course_code=CS301` | Full readiness dashboard |
| GET | `/api/v1/career/readiness?company=google` | Single company readiness |
| POST | `/api/v1/interviews/mock/start` | Start mock interview |
| POST | `/api/v1/interviews/mock/{id}/complete` | Submit answers, get rubric scores |
| GET | `/api/v1/interviews/mock/{id}/feedback` | Retrieve completed feedback |

### Services

- `PlacementReadinessEngine` — weighted rubric scoring from twin + resume + mock history
- `CareerService` — resume analyze, readiness, mock interview lifecycle
- `TwinService.apply_interview_result()` — updates communication and interview readiness

### Seed

- `app/infrastructure/seed/placement_templates.py` — 5 company rubrics
- `scripts/seed_database.py` — upserts templates on seed run
- Integration tests seed templates via `conftest.py`

## Web

- **`/career`** — readiness gauges, resume analyzer, mock interview UI
- Header nav link: **Career**

## Tests

```bash
cd backend
.venv\Scripts\pytest tests/integration/test_api_phase_f_career.py -v
```

## Out of scope (future)

- Voice mock interviews (Whisper STT) — Phase H+
- PostgreSQL migration for placement templates — production v2

## Next phase

**Phase G** — Teacher / Admin / Parent dashboards with RBAC.
