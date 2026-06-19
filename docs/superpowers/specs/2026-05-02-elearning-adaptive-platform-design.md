# Adaptive E-Learning Platform — Design Spec
**Date:** 2026-05-02  
**Author:** Chouaib (solo)  
**Deadline:** ~1 week  
**Context:** PFA 2025–2026 — 4ème Année IA & Data Science, Groupe 1A

---

## 1. Scope & Constraints

### What this project is
A full-stack adaptive e-learning web platform with 3 AI agents, a scoped learning chatbot, and an in-app analytics dashboard.

### What was cut from the original spec (and why)
| Cut | Reason |
|---|---|
| Python MESA framework | Replaced by plain Python orchestrator — same 3-agent logic, zero framework overhead. Defensible in soutenance. |
| NCF Keras training from scratch | No training data available in 1 week. Replaced by sentence-transformers cosine similarity — still HuggingFace embeddings, genuinely works. |
| PySpark | Overkill for <500 users. Pure pandas produces identical analysis with no cluster setup. |
| Power BI DirectQuery | Replaced by Chart.js dashboard in `dashboard_admin.html` — same KPIs, no licensing or connectivity risk. |
| Docker / GitHub Actions | Mentioned in docs only. Out of scope for 1-week solo build. |
| 70% test coverage | Tests written for AI agents only (the 25% evaluation criterion). |

### What was added
| Added | Reason |
|---|---|
| Scoped learning chatbot (Claude API) | Student-facing feature; off-topic questions are refused via system prompt. |

---

## 2. Overall Architecture

```
Frontend (HTML/CSS/JS/Bootstrap + Chart.js)
        ↕ fetch() via api.js
FastAPI Backend
  ├── auth_router       (JWT + bcrypt)
  ├── user_router       (learner profile)
  ├── course_router     (CRUD courses & modules)
  ├── quiz_router       (submit answers, get results)
  ├── progress_router   (track completion)
  ├── agent_router      (trigger AI pipeline)
  └── chat_router       (scoped learning chatbot)
        ↕
AI Layer (plain Python classes)
  ├── AgentOrchestrator
  │     step 1 → DiagnosticAgent   (pandas rule-based)
  │     step 2 → QuizAgent         (Claude API)        ─┐ asyncio.gather
  │             RecommendationAgent (sentence-transformers) ─┘
  └── Chatbot (inline in chat_router, Claude API)
        ↕
Firebase
  ├── Firestore         (structured data)
  └── Realtime DB       (session event logs)
```

---

## 3. Firebase Data Model

### Firestore Collections

**`users/{userId}`**
```
uid            : string
email          : string
name           : string
role           : "apprenant" | "formateur" | "admin"
level          : "beginner" | "intermediate" | "advanced"
learning_style : "visual" | "reading" | "practice"
created_at     : timestamp
```

**`courses/{courseId}`**
```
title          : string
description    : string
domain         : string          — e.g. "machine_learning", "python"
difficulty     : "beginner" | "intermediate" | "advanced"
prerequisites  : [courseId]
content_text   : string          — full text used by QuizAgent & RecommendationAgent
created_by     : userId
created_at     : timestamp
```

**`courses/{courseId}/modules/{moduleId}`** (subcollection)
```
title          : string
content_text   : string          — used for per-module quiz generation
order          : int
video_url      : string | null
pdf_url        : string | null
```

**`progress/{userId}_{courseId}`**
```
user_id         : string
course_id       : string
completion_rate : float           — (modules viewed / total modules) * 100
scores          : {moduleId: float}
time_spent      : {moduleId: int} — seconds
last_accessed   : timestamp
```

**`quiz_results/{resultId}`**
```
user_id      : string
course_id    : string
module_id    : string
score        : float
questions    : [
  {
    question : string,
    options  : [string],
    correct  : string,
    selected : string,
    feedback : string    — Claude explanation
  }
]
generated_at : timestamp
```

**`recommendations/{userId}`**
```
user_id             : string
recommended_modules : [{module_id, course_id, relevance_score, reason}]
lacunes             : [{module_id, concept, severity: "low"|"medium"|"high"}]
generated_at        : timestamp
```

**`chat_history/{userId}/messages/{messageId}`**
```
role      : "user" | "assistant"
content   : string
refused   : bool
timestamp : timestamp
```

### Realtime DB

```
session_logs/{userId}/{sessionId}/
  start_time : timestamp
  events     : [
    {type: "module_view", module_id, timestamp},
    {type: "quiz_start",  course_id, timestamp},
    {type: "chat_open",              timestamp}
  ]
```

---

## 4. Backend — FastAPI Route Signatures

### `auth_router.py`
```
POST  /auth/register          → {token, user}
POST  /auth/login             → {token, refresh_token}
POST  /auth/refresh           → {token}
```

### `user_router.py`
```
GET    /users/me              → UserSchema
PUT    /users/me              → UserSchema
GET    /users/                → [UserSchema]          (admin only)
DELETE /users/{user_id}       → 204                   (admin only)
```

### `course_router.py`
```
GET    /courses/                             → [CourseSchema]
GET    /courses/{id}                         → CourseSchema
POST   /courses/                             → CourseSchema       (formateur)
PUT    /courses/{id}                         → CourseSchema       (formateur)
DELETE /courses/{id}                         → 204                (formateur)
GET    /courses/{id}/modules/                → [ModuleSchema]
POST   /courses/{id}/modules/                → ModuleSchema       (formateur)
PUT    /courses/{id}/modules/{mod_id}        → ModuleSchema       (formateur)
DELETE /courses/{id}/modules/{mod_id}        → 204                (formateur)
```

### `quiz_router.py`
```
GET   /quiz/{course_id}/{module_id}          → QuizSchema
  — Calls QuizAgent directly. Does NOT require a prior POST /agent/run.
  — Returns cached quiz from Firestore if one exists for this module today,
    otherwise generates a new one via Claude API.
POST  /quiz/{course_id}/{module_id}/submit   → {score, feedback, results}
```

### `progress_router.py`
```
GET   /progress/                             → [ProgressSchema]
GET   /progress/{course_id}                  → ProgressSchema
POST  /progress/{course_id}/log              → 200
```

### `agent_router.py`
```
POST  /agent/run                             → {lacunes, quiz, recommendations}
GET   /agent/report                          → DiagnosticReport
GET   /agent/recommendations                 → [RecommendedModule]
```

### `chat_router.py`
```
POST  /chat/message                          → {response, refused: bool}
GET   /chat/history                          → [ChatMessage]
```

---

## 5. AI Layer

### Orchestrator — `agents/orchestrator.py`

```
AgentOrchestrator.run(user_id)
  1. DiagnosticAgent.run(user_id)          → lacune_report
  2. asyncio.gather(
       QuizAgent.run(lacune_report, module_text),
       RecommendationAgent.run(lacune_report, user)
     )                                     → (quiz, recommendations)
  3. Write all results to Firestore
  4. Return combined result
```

### DiagnosticAgent — `agents/diagnostic_agent.py`

**Input:** Firebase session logs + progress scores  
**Logic (pandas rules):**
- `avg_score < 50%` → severity `"high"`
- `avg_score 50–70%` → severity `"medium"`
- `time_spent < 60s` → flag `"skipped"`
- `quiz_attempts == 0` → flag `"not_attempted"`
- `no activity > 7 days` → `abandon_risk: true`

**Output:**
```json
{
  "user_id": "abc123",
  "lacunes": [
    {"module_id": "m1", "concept": "Linear Regression", "severity": "high"},
    {"module_id": "m3", "concept": "Overfitting", "severity": "medium"}
  ],
  "abandon_risk": true,
  "generated_at": "2026-05-02T..."
}
```

### QuizAgent — `agents/quiz_agent.py`

**Input:** `module_text: str`, `lacunes: list`, `level: str`  
**Model:** Claude API (`claude-sonnet-4-6`)

**System prompt:**
```
You are an educational quiz generator for an e-learning platform.
Generate questions ONLY about the provided course content.
Always respond in valid JSON. Never add commentary outside the JSON.
```

**User prompt template:**
```
Course content: {module_text}
Weak concepts to target: {lacunes}
Student level: {level}

Generate 5 MCQ questions. Return exactly this JSON structure:
{
  "questions": [
    {
      "question": "...",
      "options": ["A", "B", "C", "D"],
      "correct": "A",
      "feedback": "Explanation of why A is correct..."
    }
  ]
}
```

**Output:** `QuizSchema` → stored in `quiz_results` Firestore collection

### RecommendationAgent — `agents/recommendation_agent.py`

**Input:** `lacunes: list`, all modules from Firestore  
**Model:** `sentence-transformers/all-MiniLM-L6-v2`

**Logic:**
1. Encode all module `content_text` → vectors
2. Encode each lacune concept → query vectors
3. Compute cosine similarity (sklearn)
4. Rank modules by max relevance score
5. Exclude already-completed modules

**Output:**
```json
{
  "recommended_modules": [
    {"module_id": "m5", "course_id": "c2", "relevance_score": 0.87, "reason": "Recommended based on your weakness in: Overfitting"},
    {"module_id": "m2", "course_id": "c1", "relevance_score": 0.74, "reason": "Recommended based on your weakness in: Linear Regression"}
  ]
}
```
The `reason` field is a template string: `"Recommended based on your weakness in: {matched_lacune_concept}"` — not AI-generated, derived from the top matching lacune concept.
```

### Chatbot — inline in `api/chat_router.py`

**Model:** Claude API (`claude-sonnet-4-6`)  
**Context window:** last 10 messages from `chat_history` Firestore

**System prompt (hardcoded):**
```
You are a learning assistant for an e-learning platform.
Your only purpose is to help students understand course content,
clarify concepts, and support their learning journey.

If a student asks anything unrelated to education, learning, or
the course material — respond politely that you can only help
with learning-related questions. Do not answer off-topic requests
under any circumstances, even if the user insists.
```

---

## 6. Frontend

### Page Map
```
frontend/
├── index.html                       → redirect based on token + role
├── pages/
│   ├── login.html
│   ├── register.html
│   ├── dashboard_apprenant.html     → progress + lacunes + recommendations + chat widget
│   ├── dashboard_formateur.html     → student stats per course
│   ├── dashboard_admin.html         → user management + Chart.js KPIs
│   ├── cours.html                   → browse & search courses
│   ├── cours_detail.html            → modules list + enroll
│   └── quiz.html                    → adaptive quiz interface
└── assets/
    ├── css/main.css
    └── js/
        ├── api.js       → centralized fetch() with JWT header injection
        ├── auth.js      → login / register / logout / token storage
        ├── courses.js   → load & render courses and modules
        ├── quiz.js      → render questions, handle submit, show feedback
        └── chat.js      → chatbot widget (toggle, send, render, refused style)
```

### `api.js` — Central Fetch Layer
```javascript
const BASE_URL = "http://localhost:8000";

async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem("token");
  return fetch(`${BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });
}
```

### Key UI Layouts

**`dashboard_apprenant.html`:**
- Welcome header + "Run AI" button → calls `POST /agent/run`
- Progress bar cards per enrolled course
- Lacunes list with severity badges → "Take Quiz" button per lacune
- Recommended modules list with relevance scores
- Floating chatbot widget (bottom-right)

**`dashboard_admin.html`:**
- KPI cards: active learners, avg completion %, avg score, avg time
- Bar chart: completion rate per course (Chart.js)
- Histogram: score distribution across all students (Chart.js)
- Student table: name, role, level, last active, promote/delete actions

**`quiz.html`:**
- Question counter (e.g. "Question 2/5")
- Question text + 4 radio options
- Submit button → reveals Claude feedback inline
- Score summary at the end with retry option

---

## 7. Project File Structure

```
elearning/
├── .env                          (Firebase keys, JWT secret, Anthropic API key)
├── requirements.txt
├── main.py                       (FastAPI app init + router registration)
├── config/
│   └── firebase_config.py
├── agents/
│   ├── orchestrator.py
│   ├── diagnostic_agent.py
│   ├── quiz_agent.py
│   └── recommendation_agent.py
├── api/
│   ├── auth_router.py
│   ├── user_router.py
│   ├── course_router.py
│   ├── quiz_router.py
│   ├── progress_router.py
│   ├── agent_router.py
│   └── chat_router.py
├── core/
│   ├── security.py               (JWT + bcrypt)
│   ├── dependencies.py           (FastAPI dependency injection)
│   └── config.py                 (Pydantic Settings from .env)
├── schemas/
│   ├── user_schema.py
│   ├── course_schema.py
│   ├── quiz_schema.py
│   └── agent_schema.py
├── services/
│   └── firebase_service.py       (Firestore + Realtime DB read/write helpers)
├── frontend/
│   ├── index.html
│   ├── pages/
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard_apprenant.html
│   │   ├── dashboard_formateur.html
│   │   ├── dashboard_admin.html
│   │   ├── cours.html
│   │   ├── cours_detail.html
│   │   └── quiz.html
│   └── assets/
│       ├── css/main.css
│       └── js/
│           ├── api.js
│           ├── auth.js
│           ├── courses.js
│           ├── quiz.js
│           └── chat.js
├── tests/
│   ├── test_diagnostic_agent.py
│   ├── test_quiz_agent.py
│   └── test_recommendation_agent.py
├── data/
│   └── sample_logs.json
└── docs/
    └── superpowers/
        └── specs/
            └── 2026-05-02-elearning-adaptive-platform-design.md
```

---

## 8. Non-Functional Decisions

| Concern | Decision |
|---|---|
| Auth | JWT (access token 30min) + refresh token (7 days), bcrypt for passwords |
| XSS protection | All user content rendered via `textContent`, never `innerHTML` |
| SQL injection | N/A — Firebase only, no raw SQL |
| CORS | FastAPI `CORSMiddleware` restricted to `localhost` in dev |
| Rate limiting | Not implemented (out of scope for 1 week) |
| Error handling | FastAPI HTTPException with clear status codes; frontend shows user-friendly messages |

---

## 9. Out of Scope (explicitly)

- MESA framework
- NCF Keras training
- PySpark
- Power BI
- Docker / CI-CD
- K-Means / DBSCAN / Apriori clustering
- 70% test coverage (agents only)
- RGPD consent flows
