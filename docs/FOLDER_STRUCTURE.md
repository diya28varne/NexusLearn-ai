# Complete Folder Structure

This document defines the full monorepo layout for the AI-Powered Smart Virtual Classroom project.

```
AI-Powered-Smart-Virtual-Classroom/
│
├── README.md
├── .gitignore
├── .editorconfig
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_SPECIFICATION.md
│   ├── DATABASE_SCHEMA.md
│   ├── UNITY_SCENE_HIERARCHY.md
│   ├── DEVELOPMENT_ROADMAP.md
│   ├── DEPLOYMENT.md
│   ├── FOLDER_STRUCTURE.md          ← this file
│   └── assets/
│       └── dashboard-reference.png
│
├── shared/
│   ├── openapi/
│   │   └── smart-classroom-api.yaml
│   ├── constants/
│   │   ├── course_codes.json
│   │   └── scene_ids.json
│   └── dto/
│       └── README.md                # Cross-platform DTO conventions
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── pyproject.toml
│   ├── .env.example
│   ├── alembic.ini                  # if SQL migrations added later
│   ├── migrations/
│   │   └── mongo/
│   │       └── README.md
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── unit/
│   │   └── integration/
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── core/
│       │   ├── config.py
│       │   ├── security.py
│       │   ├── dependencies.py
│       │   └── logging.py
│       ├── api/
│       │   ├── v1/
│       │   │   ├── router.py
│       │   │   ├── users.py
│       │   │   ├── courses.py
│       │   │   ├── sessions.py
│       │   │   ├── ai.py
│       │   │   ├── quizzes.py
│       │   │   ├── progress.py
│       │   │   ├── objects.py
│       │   │   ├── media.py
│       │   │   └── analytics.py
│       │   └── websocket/
│       │       └── presence.py
│       ├── domain/
│       │   ├── entities/
│       │   │   ├── user.py
│       │   │   ├── course.py
│       │   │   ├── session.py
│       │   │   └── quiz.py
│       │   ├── repositories/
│       │   │   ├── user_repository.py      # ABC interfaces
│       │   │   ├── course_repository.py
│       │   │   └── session_repository.py
│       │   └── services/
│       │       ├── session_service.py
│       │       └── progress_service.py
│       ├── application/
│       │   ├── use_cases/
│       │   │   ├── create_session.py
│       │   │   ├── chat_with_tutor.py
│       │   │   ├── explain_object.py
│       │   │   ├── generate_quiz.py
│       │   │   └── submit_quiz.py
│       │   └── events/
│       │       └── handlers.py
│       ├── infrastructure/
│       │   ├── database/
│       │   │   ├── mongodb.py
│       │   │   └── repositories/
│       │   │       ├── mongo_user_repository.py
│       │   │       └── mongo_session_repository.py
│       │   ├── firebase/
│       │   │   └── auth.py
│       │   ├── cache/
│       │   │   └── redis_client.py
│       │   └── ai/
│       │       └── client_bridge.py        # Calls ai-services
│       └── schemas/
│           ├── user.py
│           ├── session.py
│           ├── ai.py
│           └── analytics.py
│
├── ai-services/
│   ├── requirements.txt
│   ├── .env.example
│   ├── orchestrator/
│   │   ├── __init__.py
│   │   ├── context_builder.py
│   │   ├── tutor_pipeline.py
│   │   └── quiz_pipeline.py
│   ├── providers/
│   │   ├── base.py
│   │   ├── openai_provider.py
│   │   ├── gemini_provider.py
│   │   └── ollama_provider.py
│   ├── prompts/
│   │   ├── tutor_system.yaml
│   │   ├── explain_object.yaml
│   │   └── generate_quiz.yaml
│   ├── rag/
│   │   └── embedding_store.py
│   └── tests/
│       └── test_orchestrator.py
│
├── unity/
│   └── SmartVirtualClassroom/
│       ├── Assets/
│       │   ├── _Project/              # See UNITY_SCENE_HIERARCHY.md
│       │   ├── Scripts/               # See UNITY_SCENE_HIERARCHY.md
│       │   ├── Plugins/
│       │   ├── Resources/
│       │   ├── StreamingAssets/
│       │   └── XR/
│       ├── Packages/
│       │   └── manifest.json
│       └── ProjectSettings/
│
├── web-dashboard/
│   ├── package.json
│   ├── next.config.js
│   ├── .env.example
│   ├── public/
│   └── src/
│       ├── app/
│       │   ├── layout.tsx
│       │   ├── page.tsx               # VirtualCampus AI dashboard
│       │   ├── courses/
│       │   └── analytics/
│       ├── components/
│       │   ├── Header.tsx
│       │   ├── CourseTabs.tsx
│       │   ├── SceneCard.tsx
│       │   ├── MetricsPanel.tsx
│       │   └── EnterButton.tsx
│       ├── lib/
│       │   └── api-client.ts
│       └── types/
│           └── api.ts
│
├── infrastructure/
│   ├── docker/
│   │   ├── docker-compose.dev.yml
│   │   └── docker-compose.prod.yml
│   ├── kubernetes/
│   │   ├── api-deployment.yaml
│   │   ├── api-service.yaml
│   │   └── ingress.yaml
│   └── terraform/
│       └── README.md
│
└── scripts/
    ├── setup-dev.ps1                  # Windows setup
    ├── setup-dev.sh                   # Linux/macOS setup
    ├── seed-database.py
    └── export-openapi.sh
```

## Directory Purpose Summary

| Directory | Layer | Responsibility |
|-----------|-------|----------------|
| `unity/` | Client | VR experience, XR interactions, scene management |
| `backend/` | API | REST endpoints, auth, business logic orchestration |
| `ai-services/` | AI | LLM providers, prompts, quiz generation |
| `web-dashboard/` | Client | Admin/student web UI, session launcher |
| `shared/` | Contract | OpenAPI, constants shared across clients |
| `infrastructure/` | DevOps | Docker, K8s, cloud provisioning |
| `docs/` | Documentation | Architecture, schemas, roadmaps |
| `scripts/` | Tooling | Setup, seeding, CI helpers |

## Naming Conventions

| Context | Convention | Example |
|---------|------------|---------|
| C# classes | PascalCase | `EducationalObject.cs` |
| C# interfaces | IPascalCase | `IApiClient.cs` |
| Python modules | snake_case | `chat_with_tutor.py` |
| API routes | kebab-case paths | `/ai/generate-quiz` |
| MongoDB collections | snake_case plural | `quiz_results` |
| Unity scenes | PascalCase | `TechLab.unity` |
| Scene IDs (API) | snake_case | `tech_lab` |
