# Smart Virtual Classroom — Unity Client (Phase 2)

Unity 6 VR client for the AI-Powered Smart Virtual Classroom. Phase 2 delivers the campus core: Bootstrap flow, XR rig, Main Tower greybox, portal system, and REST integration with the FastAPI backend.

## Requirements

- Unity 6 (6000.0.x)
- XR Interaction Toolkit 3.x (installed via manifest)
- FastAPI backend running at `http://localhost:8000` (Phase 1)
- VR headset optional (works in desktop play mode for testing)

## Quick Setup

1. **Open project** in Unity Hub:
   ```
   unity/SmartVirtualClassroom/
   ```

2. **Run one-click setup** (creates scenes, XR rig, AppConfig, build settings):
   ```
   Menu → Smart Virtual Classroom → Setup Project (Phase 2)
   ```

3. **Start backend**:
   ```powershell
   cd backend
   .\.venv\Scripts\Activate.ps1
   python scripts/seed_database.py
   uvicorn app.main:app --reload
   ```

4. **Open `Bootstrap` scene** and press **Play**.

## Architecture

```
Scripts/
├── Core/              Interfaces, ServiceLocator, constants
├── Domain/            API models, events
├── Infrastructure/    RestApiClient, SceneLoader, AppConfig
├── Application/       EnterSceneUseCase, SessionService
├── Presentation/      GameBootstrap, ScenePortal, XR locomotion
└── Editor/            Scene setup automation
```

## Scenes (Build Order)

| # | Scene | Purpose |
|---|-------|---------|
| 0 | Bootstrap | DI, API auth, XR rig (DontDestroyOnLoad) |
| 1 | MainTower | Campus hub with portal zones |
| 2 | LectureHall | Placeholder (Phase 3) |
| 3 | TechLab | Placeholder (Phase 3) |
| 4 | Library | Placeholder (Phase 3) |

## API Integration

Configured in `Assets/Resources/Config/AppConfig.asset`:

| Field | Default | Description |
|-------|---------|-------------|
| ApiBaseUrl | `http://localhost:8000/api/v1` | FastAPI endpoint |
| DevAuthToken | `dev-token` | Matches backend `DEV_AUTH_BYPASS` |
| DefaultCourseCode | `CS301` | Course for session creation |

### Flow

1. `GameBootstrap` calls `GET /users/me` with dev token
2. Loads `MainTower` scene
3. Player walks into portal trigger
4. `GET /courses/{code}/scenes/{id}` checks capacity
5. `POST /sessions` creates VR session + JWT
6. Target scene loads additively
7. `SessionHeartbeat` sends `PATCH /sessions/{id}/heartbeat` every 30s

## Controls (Desktop Testing)

| Key | Action |
|-----|--------|
| WASD | Move (if XRI continuous move configured) |
| M | Toggle wrist menu |
| Walk into portal | Enter scene |

## Portal Configuration

Each `ScenePortal` component specifies:

- **courseCode** — e.g. `CS301`
- **sceneId** — API id: `lecture_hall`, `tech_lab`, `library`
- **targetUnityScene** — Build scene name: `LectureHall`, `TechLab`, `Library`

## XR Setup

The setup tool instantiates the XRI prefab:
```
Packages/com.unity.xr.interaction.toolkit/.../XR Origin (XR Rig).prefab
```

Components added:
- `PlayerTagger` — tags XR Origin as `Player` for portal triggers
- `LocomotionController` — continuous move + teleport settings from AppConfig

For Quest builds, configure **XR Plugin Management** → OpenXR / Oculus in Project Settings.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| API connection failed | Ensure backend is running; check AppConfig URL |
| Portal does nothing | Verify `Player` tag on XR Origin |
| Scene not in build | Re-run Setup Project to refresh build settings |
| XRI prefab missing | Install XR Interaction Toolkit via Package Manager |

## Next Phase

Phase 5 — Interactive Learning is available:

1. **Smart Virtual Classroom → Setup Tech Lab (Phase 5)**
2. Optional: **Setup Library Books (Phase 5)**

See `docs/PHASE5_INTERACTIVE_LEARNING.md` for clickable 3D objects, simulations, and AI explanations.

Phase 7 — Quest performance:

1. **Smart Virtual Classroom → Apply Quest Performance (Phase 7)**

See `docs/PHASE7_HARDENING_DEPLOYMENT.md` for production deployment and profiling.

Previous phases:

- Phase 3 — **Setup Lecture Hall (Phase 3)** — `docs/PHASE3_SMART_CLASSROOM.md`
- Phase 4 — **Setup AI Tutor UI (Phase 4)** — `docs/PHASE4_AI_TUTOR.md`
