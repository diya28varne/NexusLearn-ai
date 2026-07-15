# NexusLearn AI — Student Digital Twin

## 1. Concept

The **Digital Twin** is a living model of each learner. Unlike a gradebook, it captures *how* they learn — speed, retention, confidence, and gaps — and feeds every personalization subsystem.

---

## 2. Twin Dimensions

| Dimension | Type | Range | Update triggers |
|-----------|------|-------|-----------------|
| `knowledge_score` | float | 0–1 per topic | Quizzes, lab interactions |
| `learning_speed` | float | 0–1 | Time-to-mastery vs cohort median |
| `focus_level` | float | 0–1 | Session duration, heartbeat gaps |
| `memory_retention` | float | 0–1 | Spaced recall quiz results |
| `confidence_level` | float | 0–1 | Self-rating + hint usage inverse |
| `weak_topics` | list | topic ids | Error patterns |
| `strong_topics` | list | topic ids | Mastery > 0.8 |
| `attendance_rate` | float | 0–1 | Session check-ins |
| `coding_ability` | float | 0–1 | Playground submissions |
| `communication_skills` | float | 0–1 | Mock interview rubric |
| `interview_readiness` | float | 0–1 | Aggregated career module |
| `career_goal` | enum | company/role | User setting |
| `learning_style` | enum | visual \| auditory \| practical \| reading \| kinesthetic | Inferred |

**Existing SVCR mapping:** `weak_areas` collection → partial `weak_topics` + `knowledge_score` per topic.

---

## 3. Data Model (MongoDB)

### Collection: `digital_twins`

```javascript
{
  _id: ObjectId,
  user_id: ObjectId,
  course_id: ObjectId,
  version: 42,
  updated_at: ISODate,

  dimensions: {
    learning_speed: 0.62,
    focus_level: 0.71,
    memory_retention: 0.55,
    confidence_level: 0.48,
    attendance_rate: 0.88,
    coding_ability: 0.35,
    communication_skills: 0.40,
    interview_readiness: 0.52,
    career_goal: "google_swe_intern",
    learning_style: "practical"
  },

  topic_mastery: {
    "graphs_bfs_dfs": { score: 0.42, last_seen: ISODate, error_count: 5 },
    "sorting_merge": { score: 0.78, last_seen: ISODate, error_count: 1 }
  },

  inferred_signals: {
    prefers_voice: true,
    avg_session_minutes: 38,
    peak_focus_hour_utc: 14
  }
}
```

### Collection: `twin_snapshots` (append-only)

Daily or event-triggered copies for analytics and "learning curve" charts.

### Collection: `twin_events` (event sourcing lite)

```javascript
{
  user_id, course_id, event_type, payload, delta, created_at
}
```

---

## 4. Update Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant EventBus
    participant TwinWorker
    participant DB

    Client->>API: QuizSubmitted / Chat / LabSelect
    API->>DB: Persist raw interaction
    API->>EventBus: Emit domain event
    EventBus->>TwinWorker: Async process
    TwinWorker->>DB: Load twin + cohort stats
    TwinWorker->>TwinWorker: Apply scoring rules + ML (future)
    TwinWorker->>DB: Update twin + append snapshot
    TwinWorker->>EventBus: TwinUpdated
```

**Phase B (rule-based):** Fixed weights per event type.  
**Phase I (ML):** Optional regression on cohort for `learning_speed` prediction.

---

## 5. Scoring Rules (Phase B defaults)

| Event | Delta |
|-------|-------|
| Quiz correct | +0.05 mastery on topic (cap 1.0) |
| Quiz wrong | −0.03 mastery; add weak topic if < 0.5 |
| AI tutor hint requested | −0.02 confidence signal |
| Lab completed without hints | +0.04 practical style weight |
| Session > 30 min active | +0.01 focus (cap) |

---

## 6. API (planned)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/twin/me?course_code=` | Current twin summary |
| GET | `/api/v1/twin/me/history?days=30` | Snapshots for charts |
| GET | `/api/v1/twin/me/topics` | Topic mastery map |
| POST | `/api/v1/twin/me/goal` | Set career_goal |

Extends existing `/analytics/progress/me`.

---

## 7. Privacy

- Twin data is **student-owned**; export via GDPR endpoint
- Parents see aggregated view only (no chat transcripts)
- Teachers see class aggregates + anonymized cohort comparison
