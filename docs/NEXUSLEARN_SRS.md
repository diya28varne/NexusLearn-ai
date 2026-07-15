# NexusLearn AI — Software Requirements Specification (SRS)

**Version:** 1.0 (Planning)  
**Status:** Draft for review — no implementation until approved

---

## 1. Purpose

Define functional and non-functional requirements for NexusLearn AI, an adaptive virtual university platform combining VR, web, and AI personalization.

## 2. Scope

**In scope (platform):** Authentication, virtual campus (VR + web), AI tutor, digital twin, adaptive learning, labs, analytics, teacher/admin dashboards, placement readiness (phased).

**Out of scope (v1):** Full ERP replacement, accredited degree issuance, payment processing (future phase).

---

## 3. User Personas

### P1 — Aria (Student, B.Tech CS, Year 2)

- **Goal:** Pass DSA course, prepare for Google internship
- **Pain:** Same lectures as everyone; weak at graphs; loses focus in VR without guidance
- **Needs:** Adaptive revision, mock interviews, twin dashboard showing graph mastery at 42%

### P2 — Dr. Mehta (Teacher, 120 students)

- **Goal:** Identify class-wide weak topics before exams
- **Pain:** Moodle shows submissions, not understanding
- **Needs:** Heat map of weak topics, AI-suggested remedial sessions

### P3 — Raj (Parent)

- **Goal:** Monitor son's attendance and progress without micromanaging
- **Needs:** Weekly email digest, alert if attendance drops

### P4 — Admin Priya (IT Director)

- **Goal:** Deploy campus for 3 departments, 2,000 users
- **Needs:** RBAC, audit logs, usage analytics, SSO

### P5 — Career Coach (AI persona)

- **Goal:** Convert twin data into actionable weekly plans
- **Needs:** Readiness scores, recommended projects, timeline to target company

---

## 4. Use Cases (Priority)

| ID | Use Case | Actor | Priority | Phase |
|----|----------|-------|----------|-------|
| UC-01 | Sign in with Google / email | All | P0 | A ✅ |
| UC-02 | Enter VR campus via portal | Student | P0 | A ✅ |
| UC-03 | Ask AI tutor question in VR | Student | P0 | A ✅ |
| UC-04 | Complete AI-generated quiz | Student | P0 | A ✅ |
| UC-05 | Interact with lab object → AI explain | Student | P0 | A ✅ |
| UC-06 | View progress dashboard | Student | P0 | A ✅ |
| UC-07 | Update Digital Twin after interaction | System | P0 | B |
| UC-08 | Receive next-lesson recommendation | Student | P0 | C |
| UC-09 | Upload PDF → RAG summary + flashcards | Student | P1 | D |
| UC-10 | Run code in playground + AI review | Student | P1 | E |
| UC-11 | Mock voice interview (Google mode) | Student | P1 | F |
| UC-12 | View class weak-topic heat map | Teacher | P1 | G |
| UC-13 | Schedule spaced revision | System | P1 | H |
| UC-14 | View placement readiness % | Student | P1 | I |
| UC-15 | Pair programming session | Students | P2 | J |

---

## 5. Functional Requirements (by module)

### FR-M1 Authentication

- FR-1.1: Support Student, Teacher, Admin roles (RBAC)
- FR-1.2: Firebase JWT validation on all protected routes
- FR-1.3: OAuth (Google, Microsoft) for web login
- FR-1.4: Optional face login (Phase 2+, non-blocking)

### FR-M4 Digital Twin

- FR-4.1: Maintain twin vector per student per course
- FR-4.2: Update twin on quiz, chat, lab, attendance events
- FR-4.3: Expose twin summary via API and dashboards
- FR-4.4: Version twin snapshots for audit/replay

### FR-M5 Adaptive Engine

- FR-5.1: Compute recommended next activity from twin + syllabus graph
- FR-5.2: Support remedial, on-track, and accelerated paths
- FR-5.3: Explain recommendation to student ("Because your graph score is 42%…")

### FR-M3 AI Tutor

- FR-3.1: Context-aware chat with course/scene/object injection
- FR-3.2: Generate quizzes aligned to weak topics
- FR-3.3: Voice in/out (STT/TTS)
- FR-3.4: Multi-language replies (Phase H)

### FR-M30 Placement Readiness

- FR-30.1: Aggregate DSA, projects, mocks, core subjects into company profiles
- FR-30.2: Output readiness % and top 3 improvement actions

*(Full FR list for M2–M29 deferred to module specs in roadmap phases.)*

---

## 6. Non-Functional Requirements

| ID | Requirement | Target |
|----|-------------|--------|
| NFR-01 | API availability | 99.5% staging |
| NFR-02 | AI chat p95 latency | < 8s (mock), < 12s (live LLM) |
| NFR-03 | VR Tech Lab frame rate | ≥ 72 FPS Quest |
| NFR-04 | Concurrent students (MVP) | 500 |
| NFR-05 | Data privacy | GDPR-ready export/delete |
| NFR-06 | Security | HTTPS, RBAC, audit log for admin actions |
| NFR-07 | Test coverage (backend) | ≥ 80% domain/application |
| NFR-08 | i18n | UTF-8; tutor i18n Phase H |

---

## 7. Constraints

- Monorepo: `unity/`, `backend/`, `web-dashboard/` → `web/` (React), `ai-services/`
- Existing MongoDB data must migrate without loss
- Unity client must remain playable on desktop without headset

---

## 8. Acceptance Criteria (Platform MVP = Phase A + B)

1. Student completes VR session; twin updates knowledge score
2. Dashboard shows twin dimensions and weak topics
3. Adaptive engine returns different next steps for two seeded profiles
4. All Phase A regression tests pass
5. Architecture docs approved (this package)

---

## 9. Glossary

| Term | Definition |
|------|------------|
| Digital Twin | Computational model of a learner's knowledge and behavior |
| Adaptive Engine | Service that selects next learning activity from twin + graph |
| Campus Zone | VR/web region (Lab, Library, etc.) |
| Readiness Score | 0–100% fit for a target employer profile |
