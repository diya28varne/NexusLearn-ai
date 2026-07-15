# NexusLearn AI — Adaptive Learning Engine

## 1. Purpose

Select the **next best learning activity** for each student based on Digital Twin state, syllabus graph, and learning style — instead of linear "Lesson 5 for everyone."

---

## 2. Inputs

| Input | Source |
|-------|--------|
| Twin snapshot | `digital_twins` |
| Syllabus graph | `courses.syllabus` + `knowledge_nodes` |
| Prerequisites | Knowledge graph edges |
| Forgetting schedule | Forgetting Curve Engine |
| Teacher overrides | Locked modules, due dates |
| Client context | VR scene, web page, time available |

---

## 3. Outputs

```typescript
interface AdaptiveRecommendation {
  activity_type: "lesson" | "lab" | "quiz" | "revision" | "project" | "mock_interview";
  resource_id: string;
  title: string;
  reason: string;           // human-readable for UI
  priority: "critical" | "recommended" | "optional";
  estimated_minutes: number;
  delivery_mode: "vr" | "web" | "either";
}
```

**Example:**

> Student A (graph mastery 0.42) → **Revision:** BFS/DFS lab in VR  
> Student B (graph mastery 0.91) → **Accelerate:** Lesson 8 — Advanced Graph Algorithms  
> Student C (practical style) → **Simulation:** Network packet lab instead of PDF reading

---

## 4. Decision Pipeline

```
1. Filter syllabus nodes where prerequisites satisfied
2. Remove nodes with mastery > 0.85 (unless revision due)
3. Score remaining nodes:
   score = (1 - mastery) * urgency * style_match * forgetting_pressure
4. Apply teacher constraints (exam week → prioritize weak topics)
5. Return top-1 activity + 2 alternates
```

---

## 5. Learning Style Detection (M6)

**Phase C:** Rule-based inference from telemetry:

| Signal | Style weight |
|--------|--------------|
| High video completion | auditory/visual |
| Long lab dwell time | practical/kinesthetic |
| PDF highlight density | reading |
| Whiteboard interaction | visual |

Twin field `learning_style` = argmax(style weights), updated weekly.

**Content adaptation:**

| Style | Tutor behavior |
|-------|----------------|
| Visual | Diagrams, whiteboard animations |
| Auditory | Voice-first, longer spoken explanations |
| Practical | Route to labs/simulations |
| Reading | Structured notes, bullet summaries |
| Kinesthetic | VR interactables, coding tasks |

---

## 6. Forgetting Curve Engine (M23)

Uses spaced repetition (SM-2 simplified):

```
next_review_at = f(last_review, mastery, memory_retention dimension)
```

Celery beat job daily:

- Query topics where `next_review_at <= now`
- Push `revision` recommendations to adaptive queue
- Notify via web dashboard + optional email

---

## 7. Integration Points

| Consumer | Usage |
|----------|-------|
| Unity wrist menu | "Suggested next: Tech Lab — Logic Gates" |
| Web home | Adaptive path widget |
| AI Tutor | System prompt includes recommended focus topic |
| AI Planner (M16) | Builds weekly plan from adaptive queue |

---

## 8. Phase Implementation

| Phase | Capability |
|-------|------------|
| C1 | Rule-based next lesson from weak_topics |
| C2 | Style inference + delivery mode |
| H1 | Forgetting curve scheduler |
| H2 | Teacher override + class pacing |

---

## 9. Metrics

- **Adaptation rate:** % sessions where student followed recommendation
- **Mastery velocity:** Δ knowledge_score / week vs control (linear syllabus)
- **Time-to-remediation:** Days from weak topic detected → mastery > 0.7
