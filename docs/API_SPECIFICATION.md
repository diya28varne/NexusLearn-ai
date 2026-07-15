# API Specification

Base URL: `https://api.virtualcampus.ai/v1`  
Local: `http://localhost:8000/api/v1`

Authentication: `Authorization: Bearer <Firebase JWT>`

All responses follow:

```json
{
  "success": true,
  "data": { },
  "error": null,
  "meta": { "request_id": "uuid", "timestamp": "ISO8601" }
}
```

---

## 1. Authentication & Users

### `GET /users/me`

Returns authenticated user profile with enrolled courses.

**Response `200`:**
```json
{
  "id": "64a...",
  "display_name": "Alex Kumar",
  "role": "student",
  "avatar_config": { "skin_tone": "medium", "outfit_id": "lab_coat_01" },
  "enrolled_courses": ["CS301", "PH201"]
}
```

### `PATCH /users/me`

Update preferences and avatar.

---

## 2. Courses & Scenes

### `GET /courses`

List active courses.

### `GET /courses/{course_code}`

Course detail with scenes and syllabus.

### `GET /courses/{course_code}/scenes/{scene_id}`

Scene metadata, capacity, booking status.

**Response `200`:**
```json
{
  "scene_id": "tech_lab",
  "display_name": "Tech Lab",
  "unity_scene_name": "TechLab",
  "booking_status": "open",
  "current_occupancy": 12,
  "max_capacity": 30
}
```

---

## 3. Sessions

### `POST /sessions`

Create VR session and receive launch token.

**Request:**
```json
{
  "course_code": "CS301",
  "scene_id": "tech_lab",
  "platform": "quest"
}
```

**Response `201`:**
```json
{
  "session_id": "64b...",
  "session_token": "eyJ...",
  "unity_scene_name": "TechLab",
  "expires_at": "2026-06-29T12:30:00Z"
}
```

### `PATCH /sessions/{session_id}/heartbeat`

Keep session alive; updates presence.

### `POST /sessions/{session_id}/end`

Mark session completed.

### `GET /sessions/active`

Dashboard: active session count and lab breakdown.

**Response:**
```json
{
  "total_active": 18,
  "labs_running": 3,
  "by_scene": { "tech_lab": 3, "lecture_hall": 8 }
}
```

---

## 4. AI Tutor

### `POST /ai/chat`

Text-based tutoring with context.

**Request:**
```json
{
  "message": "Explain binary search trees",
  "session_id": "64b...",
  "context": {
    "course_code": "CS301",
    "scene_id": "lecture_hall",
    "lesson_id": "week_3_bst",
    "object_id": null
  }
}
```

**Response `200`:**
```json
{
  "reply": "A binary search tree is...",
  "suggested_actions": ["show_diagram", "start_quiz"],
  "personalization_notes": ["Reinforcing weak topic: tree traversal"]
}
```

### `POST /ai/speech`

Voice interaction (multipart: audio file + JSON context).

**Response:** transcript, reply text, optional TTS audio URL.

### `POST /ai/explain-object`

Triggered by 3D object interaction.

**Request:**
```json
{
  "object_id": "cpu_chip_01",
  "scene_id": "tech_lab",
  "session_id": "64b..."
}
```

**Response:**
```json
{
  "explanation": "This model represents...",
  "animation_trigger": "highlight_pins",
  "follow_up_questions": ["What is the ALU?"]
}
```

### `POST /ai/generate-quiz`

Auto-generate quiz after lesson.

**Request:**
```json
{
  "course_code": "CS301",
  "lesson_id": "week_3_bst",
  "question_count": 5,
  "difficulty": "medium"
}
```

**Response:**
```json
{
  "quiz_id": "quiz_abc123",
  "questions": [
    {
      "question_id": "q1",
      "prompt": "What is the time complexity of BST search?",
      "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"],
      "topic_tag": "complexity_analysis"
    }
  ]
}
```

---

## 5. Quizzes & Progress

### `POST /quizzes/{quiz_id}/submit`

**Request:**
```json
{
  "answers": [
    { "question_id": "q1", "selected": "O(log n)" }
  ]
}
```

**Response:**
```json
{
  "score": 80,
  "weak_topics": ["tree_balancing"],
  "revision_recommendations": [
    { "topic": "AVL trees", "priority": "high" }
  ]
}
```

### `GET /progress/me`

Student progress overview.

### `GET /progress/me/weak-areas`

List weak areas with mastery levels.

---

## 6. Interactive Objects & Media

### `GET /objects?scene_id=tech_lab&course_code=CS301`

List interactive object metadata for scene preload.

### `GET /media/{media_id}`

Signed URL for PDF/slide/video asset.

### `GET /whiteboard/{session_id}/state`

Current whiteboard strokes/content.

### `PUT /whiteboard/{session_id}/state`

Sync whiteboard from instructor client.

---

## 7. Analytics (Dashboard)

### `GET /analytics/overview`

Dashboard bottom cards.

**Response:**
```json
{
  "students_online": 247,
  "students_online_delta": 12,
  "active_sessions": 18,
  "labs_running": 3,
  "ai_queries_today": 1200,
  "ai_avg_latency_seconds": 4.8
}
```

### `GET /analytics/ai/performance`

Time-series AI latency and query volume.

### `GET /analytics/courses/{course_code}`

Course-specific engagement metrics.

---

## 8. Presence

### `GET /presence/online-count`

Realtime online student count (cached, 30s TTL).

### WebSocket `WS /ws/presence`

Subscribe to presence updates for dashboard.

---

## 9. Error Codes

| HTTP | Code | Description |
|------|------|-------------|
| 400 | `VALIDATION_ERROR` | Invalid request body |
| 401 | `UNAUTHORIZED` | Missing/invalid JWT |
| 403 | `FORBIDDEN` | Insufficient role |
| 404 | `NOT_FOUND` | Resource not found |
| 429 | `RATE_LIMITED` | AI rate limit exceeded |
| 503 | `AI_UNAVAILABLE` | LLM provider timeout |

---

## 10. OpenAPI

Auto-generated at `/docs` (Swagger) and `/redoc` when FastAPI server runs.  
Canonical spec exported to `shared/openapi/smart-classroom-api.yaml`.
