# NexusLearn AI — Database Schema (Target)

## Storage Strategy

| Store | Data | Rationale |
|-------|------|-----------|
| **PostgreSQL** | Users, enrollments, roles, billing, departments, placement templates | ACID, relations, reporting |
| **MongoDB** | Twins, AI logs, analytics, sessions, quizzes, labs | Flexible schema, high write volume |
| **ChromaDB/FAISS** | Embeddings for library, knowledge graph | Vector search |
| **Redis** | Cache, Celery broker, rate limits | Speed |
| **Firebase** | Auth, optional realtime presence | Managed auth + RT |

**Migration note:** Current repo uses MongoDB only. Phase B introduces PostgreSQL for identity; dual-write period, then migrate user profile fields.

---

## Entity Relationship (Logical)

```mermaid
erDiagram
    USERS ||--o{ ENROLLMENTS : has
    USERS ||--o{ DIGITAL_TWINS : owns
    USERS ||--o{ TWIN_SNAPSHOTS : history
    COURSES ||--o{ ENROLLMENTS : contains
    COURSES ||--o{ KNOWLEDGE_NODES : syllabus
    KNOWLEDGE_NODES ||--o{ KNOWLEDGE_EDGES : prerequisites
    COURSES ||--o{ SCENES : campus
    USERS ||--o{ SESSIONS : creates
    USERS ||--o{ QUIZ_RESULTS : submits
    USERS ||--o{ AI_INTERACTION_LOGS : generates
    USERS ||--o{ PLACEMENT_READINESS : tracks
    DEPARTMENTS ||--o{ COURSES : offers
    TEACHERS ||--o{ CLASS_SECTIONS : leads
    CLASS_SECTIONS ||--o{ ENROLLMENTS : includes
    MEDIA_ASSETS ||--o{ COURSES : belongs
    LIBRARY_DOCUMENTS ||--o{ VECTOR_CHUNKS : embeds
```

---

## PostgreSQL Tables (new)

### `users` (mirrors Firebase UID)

```sql
CREATE TABLE users (
  id UUID PRIMARY KEY,
  firebase_uid VARCHAR(128) UNIQUE NOT NULL,
  email VARCHAR(255) NOT NULL,
  display_name VARCHAR(255),
  role VARCHAR(32) NOT NULL CHECK (role IN ('student','teacher','admin','parent')),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### `departments`, `courses`, `enrollments`

Standard relational model for admin/teacher dashboards.

### `placement_company_templates`

```sql
CREATE TABLE placement_company_templates (
  id UUID PRIMARY KEY,
  company_key VARCHAR(64),  -- google, amazon, ...
  role_key VARCHAR(64),
  rubric_json JSONB,
  version INT
);
```

---

## MongoDB Collections

### Existing (SVCR — keep)

- `users`, `courses`, `sessions`, `weak_areas`, `ai_interaction_logs`
- `generated_quizzes`, `quiz_results`, `interactive_objects`, `analytics_daily`
- `media_assets`, `whiteboard_states`

### New (NexusLearn)

| Collection | Purpose |
|------------|---------|
| `digital_twins` | Current twin state |
| `twin_snapshots` | Historical curves |
| `twin_events` | Event sourcing |
| `knowledge_nodes` | Syllabus graph nodes |
| `knowledge_edges` | Prerequisites |
| `adaptive_recommendations` | Cached next-step results |
| `forgetting_schedule` | Spaced repetition dates |
| `library_documents` | Ingested PDFs/videos metadata |
| `vector_chunk_refs` | Pointer to Chroma IDs |
| `mock_interviews` | Session recordings + rubric scores |
| `placement_readiness` | Company-specific scores |
| `gamification_profiles` | XP, badges |
| `audit_logs` | Admin actions |

---

## Indexes (critical)

```javascript
// digital_twins
{ user_id: 1, course_id: 1 } unique

// twin_snapshots
{ user_id: 1, course_id: 1, date: -1 }

// knowledge_nodes
{ course_id: 1, node_key: 1 } unique

// forgetting_schedule
{ user_id: 1, topic: 1, next_review_at: 1 }

// library_documents
{ course_id: 1, uploaded_at: -1 }
```

---

## Digital Twin ↔ Weak Areas Migration

Phase B script:

1. For each `weak_areas` doc → `digital_twins.topic_mastery[topic]`
2. Set dimensions defaults from analytics aggregates
3. Deprecate direct reads from `weak_areas` (keep collection for backward compat one release)
