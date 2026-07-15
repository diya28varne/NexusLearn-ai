# Database Schema

## Overview

| Store | Role |
|-------|------|
| **MongoDB** | Primary persistence — users, courses, sessions, quizzes, analytics |
| **Firebase Auth** | Identity provider |
| **Firebase Realtime DB / Firestore** | Online presence, room state, lightweight sync |
| **Redis** (optional) | Cache for dashboard aggregates, rate-limit counters |

Database name: `smart_virtual_classroom`

---

## 1. MongoDB Collections

### 1.1 `users`

Stores student and instructor profiles linked to Firebase UID.

```javascript
{
  _id: ObjectId,
  firebase_uid: String,          // unique, indexed
  email: String,
  display_name: String,
  role: "student" | "instructor" | "admin",
  avatar_config: {
    skin_tone: String,
    outfit_id: String,
    accessory_ids: [String]
  },
  enrolled_courses: [ObjectId],  // ref: courses
  preferences: {
    voice_enabled: Boolean,
    preferred_llm_tone: "formal" | "friendly" | "socratic",
    accessibility: { subtitles: Boolean, font_scale: Number }
  },
  created_at: ISODate,
  updated_at: ISODate,
  last_active_at: ISODate
}
```

**Indexes:** `{ firebase_uid: 1 }` unique, `{ enrolled_courses: 1 }`, `{ last_active_at: -1 }`

---

### 1.2 `courses`

```javascript
{
  _id: ObjectId,
  code: String,                  // e.g. "CS301", unique
  title: String,                 // "Data Structures"
  description: String,
  instructor_id: ObjectId,       // ref: users
  scenes: [
    {
      scene_id: String,          // "lecture_hall", "tech_lab"
      display_name: String,
      unity_scene_name: String,
      max_capacity: Number
    }
  ],
  syllabus: [
    { week: Number, topic: String, learning_objectives: [String] }
  ],
  is_active: Boolean,
  created_at: ISODate
}
```

**Indexes:** `{ code: 1 }` unique

---

### 1.3 `sessions`

Active VR/web learning sessions.

```javascript
{
  _id: ObjectId,
  session_token: String,         // unique, indexed
  user_id: ObjectId,
  course_id: ObjectId,
  scene_id: String,
  status: "pending" | "active" | "completed" | "abandoned",
  started_at: ISODate,
  ended_at: ISODate,
  duration_seconds: Number,
  metadata: {
    platform: "quest" | "pcvr" | "desktop",
    unity_version: String
  }
}
```

**Indexes:** `{ session_token: 1 }` unique, `{ user_id: 1, started_at: -1 }`, `{ status: 1, scene_id: 1 }`

---

### 1.4 `lesson_progress`

Tracks completion per student per lesson/module.

```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  course_id: ObjectId,
  lesson_id: String,
  topic: String,
  completion_percent: Number,    // 0-100
  time_spent_seconds: Number,
  last_accessed_at: ISODate,
  status: "not_started" | "in_progress" | "completed"
}
```

**Indexes:** `{ user_id: 1, course_id: 1, lesson_id: 1 }` unique compound

---

### 1.5 `quiz_results`

```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  course_id: ObjectId,
  lesson_id: String,
  quiz_id: String,
  questions: [
    {
      question_id: String,
      prompt: String,
      student_answer: String,
      correct_answer: String,
      is_correct: Boolean,
      topic_tag: String
    }
  ],
  score: Number,                 // 0-100
  total_questions: Number,
  weak_topics: [String],         // derived from incorrect answers
  generated_by_ai: Boolean,
  taken_at: ISODate
}
```

**Indexes:** `{ user_id: 1, taken_at: -1 }`, `{ user_id: 1, course_id: 1 }`

---

### 1.6 `weak_areas`

Aggregated weak topic tracking for personalized AI responses.

```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  course_id: ObjectId,
  topic: String,
  error_count: Number,
  last_error_at: ISODate,
  mastery_level: Number,         // 0.0 - 1.0
  recommended_revision: Boolean,
  updated_at: ISODate
}
```

**Indexes:** `{ user_id: 1, course_id: 1, topic: 1 }` unique compound

---

### 1.7 `ai_interaction_logs`

Audit trail for AI tutor usage and dashboard metrics.

```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  session_id: ObjectId,
  interaction_type: "chat" | "voice" | "object_explain" | "quiz_gen",
  input_text: String,
  output_text: String,
  context: {
    scene_id: String,
    object_id: String,
    lesson_id: String,
    course_code: String
  },
  llm_provider: String,
  llm_model: String,
  latency_ms: Number,
  token_count: { prompt: Number, completion: Number },
  created_at: ISODate
}
```

**Indexes:** `{ created_at: -1 }`, `{ user_id: 1, created_at: -1 }`

**TTL:** Optional 90-day TTL on `created_at` for non-audit environments.

---

### 1.8 `interactive_objects`

Metadata for clickable 3D educational objects.

```javascript
{
  _id: ObjectId,
  object_id: String,             // unique scene-local ID
  scene_id: String,
  course_id: ObjectId,
  display_name: String,
  description: String,
  knowledge_tags: [String],
  animation_triggers: [String],
  difficulty_level: Number,      // 1-5
  prefab_reference: String,
  ai_prompt_template: String
}
```

**Indexes:** `{ object_id: 1, scene_id: 1 }` unique compound

---

### 1.9 `media_assets`

Whiteboard/slide/video references.

```javascript
{
  _id: ObjectId,
  course_id: ObjectId,
  lesson_id: String,
  type: "pdf" | "slide" | "video",
  title: String,
  storage_url: String,
  thumbnail_url: String,
  page_count: Number,
  duration_seconds: Number,
  uploaded_by: ObjectId,
  created_at: ISODate
}
```

---

### 1.10 `analytics_daily`

Pre-aggregated metrics for dashboard cards.

```javascript
{
  _id: ObjectId,
  date: ISODate,                 // day boundary UTC
  students_online_peak: Number,
  active_sessions_count: Number,
  labs_running: Number,
  ai_queries_count: Number,
  ai_avg_latency_ms: Number,
  course_breakdown: {
    "CS301": { sessions: Number, ai_queries: Number }
  }
}
```

**Indexes:** `{ date: -1 }` unique

---

## 2. Firebase Structure

### 2.1 Authentication

Standard Firebase Auth users; custom claims:

```json
{
  "role": "student",
  "courseIds": ["CS301", "PH201"]
}
```

### 2.2 Realtime Database — Presence

```
presence/
  {firebase_uid}/
    online: true
    scene: "tech_lab"
    course: "CS301"
    last_seen: 1719667200000
```

### 2.3 Firestore — Room State (optional)

```
rooms/{roomId}/
  scene_id: "tech_lab"
  participants: { uid: { name, avatar_id } }
  whiteboard_state: { strokes: [...] }
  updated_at: timestamp
```

---

## 3. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : creates
    USERS ||--o{ LESSON_PROGRESS : tracks
    USERS ||--o{ QUIZ_RESULTS : submits
    USERS ||--o{ WEAK_AREAS : has
    USERS ||--o{ AI_INTERACTION_LOGS : generates
    COURSES ||--o{ SESSIONS : hosts
    COURSES ||--o{ LESSON_PROGRESS : contains
    COURSES ||--o{ MEDIA_ASSETS : includes
    COURSES ||--o{ INTERACTIVE_OBJECTS : defines
    SESSIONS ||--o{ AI_INTERACTION_LOGS : includes
    QUIZ_RESULTS }o--|| COURSES : belongs_to
```

---

## 4. Sample Seed Data

```javascript
// courses
{ code: "CS301", title: "Data Structures & Algorithms", scenes: [
  { scene_id: "main_tower", display_name: "Main Tower", unity_scene_name: "MainTower" },
  { scene_id: "lecture_hall", display_name: "Lecture Hall", unity_scene_name: "LectureHall" },
  { scene_id: "tech_lab", display_name: "Tech Lab", unity_scene_name: "TechLab" },
  { scene_id: "library", display_name: "Library", unity_scene_name: "Library" }
]}
{ code: "PH201", title: "Modern Physics" }
{ code: "NT401", title: "Network Security" }
```

---

## 5. Migration Strategy

1. **v1.0** — Core collections: users, courses, sessions, ai_interaction_logs
2. **v1.1** — quiz_results, weak_areas, lesson_progress
3. **v1.2** — interactive_objects, media_assets, analytics_daily
4. Use `migrate-mongo` or custom Alembic-style scripts in `backend/migrations/`
