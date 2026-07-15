# NexusLearn AI — React + Unity Clients

## 1. Client Strategy

NexusLearn ships on **two primary clients** that share the same backend, Digital Twin, and Adaptive Engine:

| Client | Role | When to use |
|--------|------|-------------|
| **Unity VR** | Immersive labs, lectures, campus exploration | Quest / PCVR sessions |
| **React Web** | Dashboards, coding playground, career tools, lightweight 3D campus | Browser-first, teachers, parents, admin |

Both read/write the same twin. Neither is a second-class citizen.

---

## 2. Unity VR Client (Existing + Planned)

**Path:** `unity/SmartVirtualClassroom/`  
**Rename (Phase B branding):** Display name → *NexusLearn VR*; folder rename optional.

### Scene Hierarchy (Current → Target)

```
Bootstrap (persistent)
├── GameBootstrap / ServiceLocator
├── NetworkManager
└── DontDestroyOnLoad services

MainTower (hub)
├── Portal → LectureHall
├── Portal → TechLab
├── Portal → Library
└── [Planned] Portal → Auditorium, InnovationHub, PlacementCell

LectureHall
├── WhiteboardController
├── MediaDisplay
└── AITutorPanel

TechLab
├── InteractiveObjectManager
├── CircuitSimulator
└── SimulationController

Library
└── LibraryBookInteractable

[Planned scenes]
├── Auditorium
├── InnovationHub
├── PlacementCell
└── AIResearchCenter
```

### Unity Architecture (Clean-ish)

```
Assets/
├── Core/              Bootstrap, ServiceLocator, SceneLoader
├── Domain/            Entities, interfaces (IAITutorService, IAnalyticsService)
├── Application/       Use cases (GetInteractiveObjects, ExplainObject)
├── Infrastructure/    REST clients, Firebase auth
├── Presentation/      MonoBehaviours, UI panels, XR interactables
└── Editor/            Phase setup menus (Phase 2–7)
```

### VR Feature Ownership

| Feature | Unity | Web |
|---------|-------|-----|
| Campus navigation | ✅ Primary | 🔶 R3F preview |
| Interactive labs | ✅ Primary | ⬜ Web sim fallback |
| AI Tutor voice | ✅ Primary | ✅ Text + optional voice |
| Whiteboard | ✅ Primary | ⬜ View-only sync |
| Twin wrist HUD | ⬜ Phase B | ✅ Dashboard |
| Mock interview | ⬜ Phase F | ✅ Primary |
| Coding playground | ⬜ Phase E | ✅ Primary |

### Quest Performance (Phase 7 baseline)

- `QuestPerformanceBootstrap` — fixed foveated rendering, target 72/90 FPS
- `PerformanceMonitor` — dev overlay
- LOD + occlusion for campus expansion

---

## 3. React Web Client

**Path:** `web-dashboard/` (evolve → full NexusLearn web app)

### Current (Phase A / SVCR Phase 6)

```
web-dashboard/
├── app/
│   ├── page.tsx              # Home / campus entry
│   ├── analytics/page.tsx    # Metrics overview
│   └── progress/page.tsx     # Student progress
├── components/
│   ├── Header, DashboardClient, MetricsPanel, ...
└── lib/api.ts                # REST client
```

### Target App Architecture

```
web-dashboard/  (or apps/web/)
├── app/
│   ├── (student)/
│   │   ├── page.tsx              # Adaptive home + next lesson
│   │   ├── twin/page.tsx         # Digital Twin dashboard
│   │   ├── campus/page.tsx       # R3F 3D campus (Phase D)
│   │   ├── playground/page.tsx   # Monaco editor (Phase E)
│   │   ├── library/page.tsx      # RAG library (Phase D)
│   │   └── career/page.tsx       # Resume + readiness (Phase F)
│   ├── (teacher)/
│   │   └── classes/[id]/page.tsx # Heat maps (Phase G)
│   ├── (admin)/
│   │   └── admin/page.tsx        # Users, courses (Phase G)
│   └── layout.tsx
├── components/
│   ├── ui/                       # shadcn/ui
│   ├── twin/                     # Twin charts, topic map
│   ├── campus/                   # R3F scenes (Phase D)
│   └── career/                   # Readiness gauges
├── lib/
│   ├── api/                      # Typed API modules per domain
│   └── hooks/                    # useTwin, useAdaptiveNext
└── stores/                       # Zustand or React Query cache
```

### React Three Fiber Campus (Phase D)

Browser-based campus for users without a headset:

```
<CampusCanvas>
  <MainTower />
  <ZonePortal target="tech_lab" />
  <ZonePortal target="library" />
  <PlayerAvatar />          // optional Ready Player Me
  <TwinHUD />               // next recommended activity
</CampusCanvas>
```

Shared scene metadata from backend `/courses/{code}/scenes` — same IDs Unity uses.

### Tech Stack Additions (by phase)

| Phase | Packages |
|-------|----------|
| B | Recharts / Tremor for twin curves |
| C | Adaptive path widget |
| D | `@react-three/fiber`, `@react-three/drei` |
| E | `@monaco-editor/react` |
| F | Voice API (WebRTC or ElevenLabs) for mock interviews |
| G | Data tables (TanStack Table), heat map charts |

---

## 4. Shared Contracts

| Contract | Location | Purpose |
|----------|----------|---------|
| OpenAPI | `shared/openapi/` | Source of truth for REST |
| DTOs | `shared/dto/` | C# + TypeScript parity |
| Scene IDs | `shared/constants/scenes.json` | Unity ↔ Web zone keys |
| Event names | `shared/constants/events.json` | Twin update events |

---

## 5. Authentication Flow (Both Clients)

```
1. User signs in via Firebase (email/OAuth)
2. Client exchanges Firebase ID token → backend JWT
3. All API calls: Authorization: Bearer <jwt>
4. Dev mode: DEV_AUTH_BYPASS + dev-token (local only)
```

Unity stores token in secure player prefs; web uses httpOnly cookie or memory + refresh.

---

## 6. Realtime (Phase J)

| Channel | Client | Use |
|---------|--------|-----|
| WebSocket `/ws/presence` | Web dashboard | Live online count |
| WebSocket `/ws/collab/{room}` | Web + Unity | Pair programming, group labs |
| Firebase RTDB (optional) | Unity | Low-latency whiteboard strokes |

---

## 7. Branding Guidelines

| Element | Value |
|---------|-------|
| Product name | **NexusLearn AI** |
| VR app title | NexusLearn VR |
| Web title | NexusLearn — Adaptive Virtual University |
| Tagline | *Every student gets a different university experience.* |
| Primary accent | Deep indigo + electric cyan (define in Tailwind theme Phase B) |

Legacy "Smart Virtual Classroom" strings remain in code until Phase B rebrand pass.
