0# Phase 5 — Interactive Learning (Tech Lab)

Phase 5 adds **clickable 3D educational objects**, **procedural animations**, a **logic-gate simulation**, and **AI-triggered explanations** when learners interact with props in the Tech Lab (and Library books).

## Backend

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/objects?course_code=&scene_id=` | List interactive objects for a scene |
| `GET` | `/api/v1/objects/{object_id}?scene_id=` | Single object metadata |
| `POST` | `/api/v1/ai/explain-object` | AI explanation + animation trigger (Phase 4) |

### Seeded objects (CS301)

**Tech Lab (`tech_lab`):** `cpu_chip_01`, `circuit_board_01`, `microscope_01`, `logic_gate_01`, `beaker_01`

**Library (`library`):** `book_algorithms_01`, `book_networks_01`

### Run & test

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python scripts/seed_database.py
pytest tests/integration/test_api_phase5_objects.py -v
```

## Unity

### New scripts

| Script | Role |
|--------|------|
| `EducationalObject` | XRI interactable; highlight, click/select → AI explain |
| `InteractiveObjectManager` | Preloads object catalog from `/objects` |
| `ObjectExplainPanel` | Overlay UI for AI explanations |
| `SimulationController` | Starts circuit demo when logic gate is explained |
| `CircuitSimulator` | AND-gate toggles + output LED |
| `TechLabController` | Scene orchestrator |
| `LibraryBookInteractable` | Library variant of educational object |

### Editor setup

1. Run **Phase 2** → **Phase 4** setup first (Bootstrap, XR rig, AI tutor).
2. **Smart Virtual Classroom → Setup Tech Lab (Phase 5)** — full Tech Lab scene.
3. Optional: **Setup Library Books (Phase 5)** — adds clickable books to Library.

### In Play mode

1. Start backend with `DEV_AUTH_BYPASS=true` and seed data.
2. Open **Bootstrap** → Play → enter **Tech Lab** portal.
3. **Click** or **XR-ray select** any labeled object (CPU, circuit board, microscope, logic gate, beaker).
4. The **Object Explain** panel shows the AI tutor response; objects play highlight animations.
5. Explaining the **Logic Gate** activates the **AND-gate simulation** zone (toggle inputs A/B).

### Keyboard shortcuts

| Key | Action |
|-----|--------|
| `O` | Close object explain panel |
| `T` | Toggle AI tutor panel (Phase 4) |

## Architecture flow

```mermaid
sequenceDiagram
    participant User
    participant EducationalObject
    participant AITutorService
    participant API
    participant ObjectExplainPanel

    User->>EducationalObject: Select / click
    EducationalObject->>AITutorService: ExplainObject(id, scene)
    AITutorService->>API: POST /ai/explain-object
    API-->>AITutorService: explanation + animation_trigger
    AITutorService-->>EducationalObject: response
    EducationalObject->>ObjectExplainPanel: ShowExplanation
    EducationalObject->>EducationalObject: PlayAnimation
```

## Next phase

Phase 6 — Analytics dashboard and instructor web UI (`docs/DEVELOPMENT_ROADMAP.md`).
