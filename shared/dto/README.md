# Cross-Platform DTO Conventions

Shared data transfer objects are defined in:

- **Backend:** `backend/app/schemas/` (Pydantic models, source of truth)
- **OpenAPI:** `shared/openapi/smart-classroom-api.yaml` (exported contract)
- **Unity:** `unity/.../Infrastructure/Network/Dto/` (C# classes matching OpenAPI)
- **Web:** `web-dashboard/src/types/api.ts` (TypeScript interfaces)

When modifying API contracts, update in order: Pydantic schema → OpenAPI export → client DTOs.
