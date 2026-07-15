# Unity Scene Hierarchy & Project Structure

## 1. Unity Project Layout

Project path: `unity/SmartVirtualClassroom/`

```
SmartVirtualClassroom/
├── Assets/
│   ├── _Project/                    # All custom project content
│   │   ├── Art/
│   │   │   ├── Materials/
│   │   │   ├── Models/
│   │   │   ├── Textures/
│   │   │   └── Animations/
│   │   ├── Audio/
│   │   │   ├── SFX/
│   │   │   └── Voice/
│   │   ├── Prefabs/
│   │   │   ├── Environment/
│   │   │   ├── Interactables/
│   │   │   ├── UI/
│   │   │   ├── Avatars/
│   │   │   └── XR/
│   │   ├── Scenes/
│   │   │   ├── Bootstrap.unity
│   │   │   ├── MainTower.unity
│   │   │   ├── LectureHall.unity
│   │   │   ├── TechLab.unity
│   │   │   └── Library.unity
│   │   ├── ScriptableObjects/
│   │   │   ├── Config/
│   │   │   └── ObjectDefinitions/
│   │   └── Settings/
│   │       └── SmartVirtualClassroom.inputactions
│   ├── Scripts/
│   │   ├── Core/                    # DI, bootstrap, constants
│   │   ├── Domain/                  # Pure C# models
│   │   ├── Application/             # Use cases
│   │   ├── Infrastructure/          # API, Firebase, audio
│   │   ├── Presentation/            # MonoBehaviours, UI, XR
│   │   └── Editor/                  # Custom inspectors, build tools
│   ├── Plugins/                     # Third-party (PDF renderer, etc.)
│   ├── Resources/
│   │   └── Config/
│   │       └── AppConfig.asset
│   ├── StreamingAssets/
│   │   └── Media/                   # Offline fallback content
│   └── XR/
│       ├── XRGeneralSettings.asset
│       └── XRI/
├── Packages/
│   └── manifest.json
└── ProjectSettings/
```

---

## 2. Required Unity Packages

| Package | Version | Purpose |
|---------|---------|---------|
| XR Plugin Management | 4.x | Quest / OpenXR / SteamVR |
| XR Interaction Toolkit | 3.x | Grab, ray, locomotion |
| TextMeshPro | Built-in | UI text |
| Input System | 1.x | Unified input |
| Universal RP | 17.x | Rendering (Unity 6) |
| Addressables | 2.x | Async scene/asset loading |
| Newtonsoft Json | NuGet | API deserialization |

---

## 3. Scene List & Build Order

| Order | Scene | Purpose |
|-------|-------|---------|
| 0 | `Bootstrap` | Init services, auth, load course config |
| 1 | `MainTower` | Campus hub / navigation spawn |
| 2 | `LectureHall` | Smart classroom + whiteboard |
| 3 | `TechLab` | Interactive lab simulations |
| 4 | `Library` | Quiet study + media access |

**Addressables groups:** Each environment scene is addressable for additive loading from Main Tower portals.

---

## 4. Scene Hierarchy Templates

### 4.1 Bootstrap.unity

```
Bootstrap (Scene)
├── [Managers]
│   ├── GameBootstrap           → GameBootstrap.cs (DontDestroyOnLoad)
│   ├── ServiceLocator          → Registers IApiClient, IAudioService
│   ├── SceneLoader             → Addressables scene transitions
│   └── EventBus                → Domain event dispatcher
├── [XR Origin]
│   └── XR Origin (XR Rig)      → XROrigin + Camera Offset
│       ├── Main Camera
│       ├── Left Controller     → XRController + XRRayInteractor
│       ├── Right Controller    → XRController + XRDirectInteractor
│       └── Locomotion System   → ContinuousMove + Teleportation
└── [UI]
    └── LoadingCanvas (World Space)
        ├── ProgressBar
        └── StatusText
```

### 4.2 MainTower.unity (Virtual Campus Hub)

```
MainTower (Scene)
├── Environment
│   ├── Lighting
│   │   ├── Directional Light
│   │   └── Reflection Probes
│   ├── Skybox / Volume Profile
│   ├── Terrain / Ground
│   ├── MainTower_Building      → Static mesh colliders
│   │   ├── Lobby
│   │   ├── Elevator_01
│   │   └── NavigationMesh      → NavMeshSurface (NPCs optional)
│   └── Outdoor_Area
├── PortalZones
│   ├── Portal_LectureHall      → ScenePortal.cs → LectureHall
│   ├── Portal_TechLab          → ScenePortal.cs → TechLab
│   └── Portal_Library          → ScenePortal.cs → Library
├── SpawnPoints
│   ├── DefaultSpawn
│   └── ReturnSpawn_Elevator
├── Interactables
│   ├── InfoKiosk_01            → CourseInfoPanel
│   └── CampusMap               → Interactive map UI
├── Avatars
│   └── RemoteAvatarManager     → Spawn remote player avatars
└── UI
    ├── WristMenuCanvas         → Course select, settings, AI tutor toggle
    └── NotificationPanel
```

### 4.3 LectureHall.unity (Smart Classroom)

```
LectureHall (Scene)
├── Environment
│   ├── Hall_Room               → Seating, walls, acoustics
│   ├── Instructor_Stage
│   └── Student_Desk_Area
├── SmartClassroom
│   ├── WhiteboardSystem
│   │   ├── WhiteboardSurface   → Mesh + WhiteboardController.cs
│   │   ├── PenTools            → XR grab pens
│   │   └── StrokeSync          → Sync strokes to backend
│   ├── MediaDisplay
│   │   ├── ProjectorScreen     → RenderTexture target
│   │   ├── PDFViewer           → PDF display component
│   │   ├── SlideController     → Next/prev slide
│   │   └── VideoPlayerPanel    → Unity VideoPlayer
│   └── SeatingInteraction
│       └── Desk_Interactable   → Sit/stand trigger
├── AI_Tutor
│   ├── TutorUIPanel            → World-space chat UI
│   ├── VoiceCapture            → Microphone → API
│   └── TTSPlayback             → AudioSource for responses
├── Avatars
│   ├── LocalAvatarRoot
│   └── RemoteAvatarsContainer
└── SpawnPoints
    └── StudentEntry
```

### 4.4 TechLab.unity (Interactive Laboratory)

```
TechLab (Scene)
├── Environment
│   ├── Lab_Room
│   ├── Workbench_01..N
│   └── Safety_Equipment
├── InteractiveObjects
│   ├── CPU_Model               → EducationalObject.cs
│   │   ├── HighlightOutline
│   │   ├── AnimationController
│   │   └── InfoPanelAnchor
│   ├── CircuitBoard            → Simulation trigger
│   ├── Microscope              → Zoom interaction
│   └── ChemicalBeaker          → Pour animation + AI explain
├── Simulations
│   ├── CircuitSimulator        → Logic gate demo
│   └── PhysicsDemo             → Newton's cradle etc.
├── LabEquipment
│   ├── VR_Lab_Booking_Status   → UI: "Booking open"
│   └── EnterSessionTrigger     → Validates session token
└── AI_Integration
    └── ObjectExplainBridge     → POST /ai/explain-object
```

### 4.5 Library.unity

```
Library (Scene)
├── Environment
│   ├── Library_MainHall
│   ├── Bookshelves (instanced)
│   └── Study_Carrels
├── Interactables
│   ├── Book_Interactable       → Opens media / AI summary
│   ├── CatalogTerminal         → Search course materials
│   └── QuietZone_Trigger       → Mutes notifications
├── MediaAccess
│   └── EBookViewer
└── SpawnPoints
    └── LibraryEntry
```

---

## 5. Core Prefabs

| Prefab | Path | Components |
|--------|------|------------|
| `XR_Rig.prefab` | Prefabs/XR/ | XROrigin, locomotion, interactors |
| `StudentAvatar.prefab` | Prefabs/Avatars/ | AvatarConfig, nameplate, animation |
| `EducationalObject.prefab` | Prefabs/Interactables/ | XRSimpleInteractable, EducationalObject |
| `Whiteboard.prefab` | Prefabs/Environment/ | WhiteboardController, stroke renderer |
| `TutorPanel.prefab` | Prefabs/UI/ | Chat UI, voice button, quiz launcher |
| `Portal.prefab` | Prefabs/Environment/ | ScenePortal, trigger collider, VFX |

---

## 6. C# Script Organization (SOLID)

```
Scripts/
├── Core/
│   ├── Interfaces/
│   │   ├── IApiClient.cs
│   │   ├── ISceneLoader.cs
│   │   ├── IAITutorService.cs
│   │   └── IEventBus.cs
│   ├── Bootstrap/
│   │   └── GameBootstrap.cs
│   └── Constants/
│       └── SceneNames.cs
├── Domain/
│   ├── Models/
│   │   ├── StudentProfile.cs
│   │   ├── SessionContext.cs
│   │   ├── QuizQuestion.cs
│   │   └── EducationalObjectData.cs
│   └── Events/
│       └── ObjectSelectedEvent.cs
├── Application/
│   ├── UseCases/
│   │   ├── EnterSceneUseCase.cs
│   │   ├── AskTutorUseCase.cs
│   │   ├── ExplainObjectUseCase.cs
│   │   └── SubmitQuizUseCase.cs
│   └── Services/
│       └── SessionManager.cs
├── Infrastructure/
│   ├── Network/
│   │   ├── RestApiClient.cs
│   │   └── Dto/ (API response models)
│   ├── Firebase/
│   │   └── PresenceService.cs
│   └── Audio/
│       ├── VoiceCaptureService.cs
│       └── TTSPlaybackService.cs
└── Presentation/
    ├── XR/
    │   ├── LocomotionController.cs
    │   └── InteractionFeedback.cs
    ├── Classroom/
    │   ├── WhiteboardController.cs
    │   └── MediaDisplayController.cs
    ├── Learning/
    │   ├── EducationalObject.cs
    │   └── SimulationController.cs
    ├── AI/
    │   ├── AITutorPanelController.cs
    │   └── QuizUIController.cs
    ├── Avatars/
    │   └── AvatarController.cs
    └── UI/
        ├── WristMenuController.cs
        └── DashboardLauncher.cs
```

---

## 7. XR Interaction Patterns

| Interaction | XRI Component | Script Hook |
|-------------|---------------|-------------|
| Grab object | XRGrabInteractable | EducationalObject.OnGrab |
| Point & select | XRRayInteractor | Trigger AI explanation |
| Teleport | TeleportationProvider | LocomotionController |
| UI click | XRUIInputModule | TutorPanel buttons |
| Haptic feedback | XRBaseController | InteractionFeedback |

---

## 8. Scene Loading Flow

```mermaid
flowchart TD
    A[Bootstrap Load] --> B[Authenticate / Load Config]
    B --> C[Main Tower Spawn]
    C --> D{User selects portal}
    D -->|Lecture Hall| E[Load LectureHall additive]
    D -->|Tech Lab| F[Validate session token]
    F --> G[Load TechLab additive]
    D -->|Library| H[Load Library additive]
    E --> I[Register scene objects with AI context]
    G --> I
    H --> I
```

---

## 9. Layer & Tag Conventions

| Layer | Usage |
|-------|-------|
| Default | Static environment |
| Interactable | Educational objects |
| UI | World-space canvases |
| RemotePlayer | Other avatars |
| Teleport | Teleportation areas |

| Tag | Usage |
|-----|-------|
| `Player` | XR Origin root |
| `EducationalObject` | AI-triggerable items |
| `Portal` | Scene transition zones |
| `SpawnPoint` | Player spawn locations |

---

## 10. Performance Targets (Quest / PC VR)

- **Frame rate:** 72 FPS (Quest), 90 FPS (PC VR)
- **Draw calls:** < 150 per camera (batching + LOD)
- **Poly budget:** < 500K visible tris per scene
- **Addressables:** Preload critical assets during portal transition loading screen
