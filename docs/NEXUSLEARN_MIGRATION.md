# NexusLearn AI — Migration from Smart Virtual Classroom

## 1. Strategy

**Evolve, don't rewrite.** NexusLearn Phase A is the existing SVCR codebase (Phases 1–7). New work extends bounded contexts and adds collections/APIs — it does not replace working features.

```
Smart Virtual Classroom (SVCR)  →  NexusLearn AI Phase A (Foundation)
                                 →  Phase B+ (incremental modules)
```

---

## 2. What We Keep (No Changes Required)

| Asset | Path | NexusLearn module |
|-------|------|-------------------|
| FastAPI app structure | `backend/app/` | All modules |
| MongoDB repositories | `backend/app/infrastructure/` | Twin, analytics, labs |
| Auth middleware | `backend/app/core/` | M1, M28 |
| AI orchestrator | `ai-services/` | M3 |
| Unity scenes + scripts | `unity/SmartVirtualClassroom/` | M2, M8 |
| Web dashboard | `web-dashboard/` | M17 → expand |
| Docker / K8s / CI | `infrastructure/`, `.github/` | DevOps |
| Tests | `backend/tests/` | Quality baseline |
| Docs Phases 1–7 | `docs/PHASE*.md` | Historical reference |

---

## 3. What We Rename (Branding — Phase B)

| Current | Target | Scope |
|---------|--------|-------|
| "Smart Virtual Classroom" | **NexusLearn AI** | README, docs, UI strings |
| "VirtualCampus AI" (web) | **NexusLearn** | Web dashboard title |
| Unity editor menu | "NexusLearn" submenu | Optional; keep old menu alias |
| Repo folder name | `nexuslearn-ai` | Optional GitHub rename |

**Code identifiers:** Keep `SmartVirtualClassroom` namespace in Unity C# until a dedicated refactor PR — avoids breaking scenes/prefabs.

---

## 4. What We Extend

### Backend

| Existing | Extension | Phase |
|----------|-----------|-------|
| `weak_areas` collection | → `digital_twins.topic_mastery` | B |
| `/analytics/progress/me` | Composed from twin API | B |
| `analytics_service.py` | Twin snapshot rollups | B |
| `seed_database.py` | Twin seed data | B |
| Event hooks on quiz submit | Emit `QuizSubmitted` → twin worker | B |
| MongoDB only | + PostgreSQL for placements/users | F |
| Single process API | + Celery workers + Redis | B |

### Web Dashboard

| Existing | Extension | Phase |
|----------|-----------|-------|
| `/progress` | Link to `/twin` detailed view | B |
| `/analytics` | Twin dimension charts | B |
| Home page | Adaptive "next up" widget | C |
| — | `/library`, `/playground`, `/career` | D–F |

### Unity

| Existing | Extension | Phase |
|----------|-----------|-------|
| `IAITutorService` | Pass twin context in prompts | B |
| Analytics HUD | Twin wrist panel | B |
| Tech Lab | Adaptive highlight on recommended object | C |
| 4 scenes | +4 campus zones | K |

---

## 5. Data Migration Plan (Phase B)

### Step 1 — Create collections

```javascript
// Run via migration script: scripts/migrate_weak_areas_to_twins.py
db.digital_twins.createIndex({ user_id: 1, course_id: 1 }, { unique: true })
```

### Step 2 — Backfill from weak_areas

For each document in `weak_areas`:

```javascript
{
  user_id, course_id,
  dimensions: { /* defaults from NEXUSLEARN_DIGITAL_TWIN.md */ },
  topic_mastery: {
    [topic]: { score: derived_from_weak_area, last_seen, error_count }
  }
}
```

### Step 3 — Dual-read period (1 release)

- Twin API primary
- `weak_areas` still written for backward compat
- Deprecation header on old analytics fields

### Step 4 — Remove dual-write

- Delete direct `weak_areas` writes
- Keep collection read-only for audit

---

## 6. API Compatibility

| Old endpoint | New endpoint | Notes |
|--------------|--------------|-------|
| `/analytics/progress/me` | Keep; internally calls twin | No breaking change |
| `/analytics/overview` | Keep | Teacher aggregate unchanged |
| — | `/twin/me` | New canonical student profile |

OpenAPI version bump: `1.x` → document new routes in `shared/openapi/nexuslearn-v1.yaml`.

---

## 7. Environment Variables (Additions by Phase)

### Phase B

```env
CELERY_BROKER_URL=redis://localhost:6379/0
TWIN_UPDATE_ASYNC=true
```

### Phase D

```env
CHROMA_HOST=localhost
CHROMA_PORT=8001
EMBEDDING_MODEL=text-embedding-3-small
```

### Phase F

```env
DATABASE_URL=postgresql://user:pass@localhost:5432/nexuslearn
```

Existing `.env` files remain valid; new vars are optional until their phase.

---

## 8. Documentation Map

| SVCR doc | NexusLearn equivalent |
|----------|----------------------|
| `docs/ARCHITECTURE.md` | `docs/NEXUSLEARN_ARCHITECTURE.md` (superset) |
| `docs/DATABASE_SCHEMA.md` | `docs/NEXUSLEARN_DATABASE_SCHEMA.md` |
| `docs/API_SPECIFICATION.md` | `docs/NEXUSLEARN_API_OVERVIEW.md` + existing spec |
| `docs/DEVELOPMENT_ROADMAP.md` | `docs/NEXUSLEARN_ROADMAP.md` |
| `docs/UNITY_SCENE_HIERARCHY.md` | `docs/NEXUSLEARN_CLIENTS.md` § Unity |

Keep SVCR docs as **implementation history**; link from README.

---

## 9. Risk Register

| Risk | Mitigation |
|------|------------|
| Scope creep in one prompt | Enforce phase boundaries in ROADMAP |
| Twin data inconsistent | Event sourcing + idempotent workers |
| Unity/Web drift | Shared DTOs in `shared/dto/` |
| PostgreSQL added too early | Defer to Phase F; Mongo sufficient for B–E |
| Breaking VR builds on rebrand | Display strings only; no namespace rename yet |

---

## 10. Phase B Checklist (First Implementation PR)

- [ ] `digital_twins` repository + schemas
- [ ] Twin API router mounted at `/api/v1/twin`
- [ ] Quiz submit triggers twin update
- [ ] Migration script + seed update
- [ ] Web `/twin` page
- [ ] Integration tests
- [ ] README NexusLearn header
- [ ] `NEXUSLEARN_INDEX.md` review checklist ticked
