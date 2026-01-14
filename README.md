# QuizBuilder Pro

**Version:** 0.1.0
**Status:** Phase 0 Complete - Infrastructure Ready
**Core Objective:** A zero-friction, AI-augmented platform for creating interactive quizzes, featuring absolute data integrity and "Time Travel" undo capabilities.

---

## Quick Start

### Prerequisites
- Python 3.13+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Activate virtual environment
source venv/bin/activate

# Install dependencies (already done if venv exists)
pip install -r requirements.txt

# Run the development server
uvicorn app.main:app --reload

# In another terminal, run tests
pytest
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# In another terminal, run type checking
npm run type-check

# Run tests
npm run test
```

Frontend will be available at: `http://localhost:5173`

### Verify Installation

1. Start the backend server
2. Start the frontend dev server
3. Open `http://localhost:5173` in your browser
4. You should see the landing page with backend status showing "ok"

---

## Project Structure

```text
/quizbuilder-pro
├── /api-contracts          # OpenAPI specifications (source of truth)
│   ├── openapi.yaml        # Main API contract
│   └── schemas/            # Reusable schema definitions
│
├── /backend                # Python 3.13 + FastAPI
│   ├── /app
│   │   ├── /models         # Pydantic models
│   │   ├── /services       # Business logic
│   │   ├── /api            # Route handlers
│   │   └── main.py         # FastAPI app
│   ├── /tests
│   │   ├── /unit
│   │   └── /integration
│   ├── venv/               # Python virtual environment
│   ├── pyproject.toml
│   └── requirements.txt
│
├── /frontend               # React + TypeScript + Vite
│   ├── /src
│   │   ├── /api            # Generated types & API client
│   │   ├── /components     # React components
│   │   ├── /hooks          # Custom hooks
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
│
└── README.md
```

---

## 1. The Architect's Vision
**Role:** Project Architect  
**Focus:** System Design, Data Structures, and Integrity

### High-Level Architecture
We are building a **Single-User, In-Memory System**. Since data is ephemeral (RAM-only), the architecture must be robust enough to handle complex state changes (AI edits, manual edits, undos) without crashing.

**Core Concept: Event Sourcing Lite** To enable "Time Travel," we won't just store the current state of a quiz. We will store the **Audit Log** of every action (Create, Update, Delete) and rebuild the state or revert it by traversing this log.

### Resource Model (The Schema)
These resources define our domain boundary:

1.  **User:** (Singleton) The global admin with full permissions.
2.  **Quiz:** The root aggregate. Contains metadata (Title, Theme, Creation Date).
3.  **Question:** Owned by a Quiz.
4.  **Audit:** The "Source of Truth."
    * *Fields:* `event_id`, `timestamp`, `action_type` (e.g., `ADD_QUESTION`, `AI_REFACTOR`), `payload`, `snapshot_before`, `snapshot_after`.
5.  **ChatSession:** Represents a conversation context with the AI.
6.  **TokensUsed:** Telemetry for AI cost tracking.

---

## 2. Backend Engineering Plan
**Role:** Lead Backend Engineer  
**Stack:** Python 3.13, FastAPI, Pytest  
**Mandate:** "If it isn't tested, it doesn't exist."

### 2.1 API Structure (REST)
We will expose clear endpoints for the Frontend to consume.

* `GET /quizzes/{id}` - Returns current state.
* `POST /quizzes/{id}/cmd` - **The Command Pattern Endpoint.** Instead of standard CRUD, we send distinct commands like `{"action": "update_title", "value": "New Name"}`. This writes to the **Audit** log automatically.
* `POST /quizzes/{id}/chat` - Sends a user prompt. The Backend acts as an Orchestrator:
    1.  Receives prompt (e.g., "Make question 3 harder").
    2.  Calls LLM (OpenAI/Claude) with the current Quiz JSON.
    3.  LLM returns structured JSON (Function Call).
    4.  Backend executes the change -> **Writes to Audit Log** -> Returns new state.
* `POST /quizzes/{id}/rollback` - Accepts a specific `audit_id` to revert the quiz to that state instantly.

### 2.2 The "Zero Bug" Testing Strategy
We will utilize **Python 3.13**'s advanced typing and specific testing layers:

1.  **Logic Tests (100% Coverage):**
    * Test the "Time Travel" mechanic rigorously.
    * *Scenario:* Create Quiz -> Add Q1 -> AI Modify Q1 -> Delete Q1 -> **Rollback to step 2**. Verify Q1 exists exactly as it was.
2.  **Property-Based Testing (Hypothesis):**
    * Generate thousands of random actions (add, delete, move questions) to ensure the In-Memory store never enters an invalid state (e.g., a question pointing to a non-existent quiz).
3.  **AI Mocking:**
    * We will **not** hit real AI APIs in tests. We will use strict **Mock Interfaces** to simulate AI responses (e.g., "AI suggests 3 new questions") to ensure our command parser handles the structure correctly.

---

## 3. Frontend Engineering Plan
**Role:** Lead Frontend Engineer  
**Stack:** React (Vite) + TypeScript + Tailwind CSS  
**Mandate:** Modern, Responsive, Split-View UI

### 3.1 UX Design: The "Co-Pilot" Layout
The UI is divided into two distinct panes to visualize the "Human + AI" workflow.

* **Left Pane (The Canvas):** The visual representation of the Quiz.
    * Drag-and-drop question ordering.
    * Inline editing for text/answers.
    * **"Time Travel Slider":** A UI element showing history. Dragging it back visually reverts the quiz state instantly.
* **Right Pane (The Intelligence):** The Chat Interface.
    * Standard chat bubble UI.
    * **"Diff" Previews:** When AI suggests changes, we show a "Diff" card (e.g., *"Replacing 'Cat' with 'Feline' in Q2"*). User clicks "Apply" or "Reject".

### 3.2 State Management
* **Zustand (React):** Chosen for simplicity and speed.
* **Optimistic UI:** When a user deletes a question, we remove it from the UI immediately while sending the API request. If the API fails (rare in-memory, but possible), we roll back automatically.

---

## 4. Implementation Phases (Functional Milestones)

### Phase 0: Project Infrastructure ✅ COMPLETE
**User Can:**
- Run backend server and see health check
- Run frontend and see landing page
- Both servers communicate successfully

**Deliverables:**
- ✅ Complete directory structure
- ✅ API contracts (OpenAPI specification)
- ✅ Python 3.13 backend with FastAPI
- ✅ React + TypeScript + Tailwind frontend
- ✅ Tests passing (100% backend coverage)
- ✅ Development environment ready

---

### Phase 1: Manual Quiz Creation 🔄 NEXT
**User Can:**
- Create a new quiz with a title
- Add/edit/delete questions manually
- See the quiz update in real-time

**Demo Scenario:**
1. User creates quiz "Geography 101"
2. Adds 3 multiple-choice questions
3. Edits question text
4. Deletes a question
5. Sees final quiz with updated questions

**E2E Test:**
```
Given: Empty system
When: User creates quiz "Math Quiz"
And: Adds question "What is 2+2?" with answers [3,4,5,6] (correct: 4)
Then: GET /quizzes/{id} returns quiz with question
And: Frontend displays question correctly
```

---

### Phase 2: Time Travel (Undo/Redo)
**User Can:**
- See history of all changes
- Rollback to any previous state
- Verify quiz restored exactly

**Demo Scenario:**
1. Create quiz with 3 questions
2. Delete question 2, edit question 3
3. Open history - see all events
4. Drag slider back - questions revert
5. Can undo AI and manual changes

**E2E Test:**
```
Given: Quiz with Q1, Q2, Q3
When: User deletes Q2 and edits Q3
And: User requests rollback to before delete
Then: Quiz has Q1, Q2 (original), Q3 (original)
And: Audit log contains all events
```

---

### Phase 3: AI Co-Pilot (Basic Chat)
**User Can:**
- Chat with AI about the quiz
- AI suggests changes with diff preview
- User approves/rejects suggestions
- AI changes appear in history

**Demo Scenario:**
1. User has quiz with 2 easy questions
2. Types: "Make these questions harder"
3. AI shows diff preview
4. User approves
5. Questions update to harder versions
6. Can undo AI changes

**E2E Test:**
```
Given: Quiz with easy question "What is 2+2?"
When: User asks AI "make this harder"
And: AI responds with "What is 2^8?"
And: User approves
Then: Question updates
And: Audit log shows AI_MODIFICATION
And: User can rollback
```

---

### Phase 4: Advanced AI Features
**User Can:**
- Ask AI to generate entire quiz from topic
- Request bulk operations
- Get explanations for answers
- Adjust difficulty levels

**Demo Scenario:**
1. User opens blank app
2. Types: "Create 10-question quiz about Ancient Rome"
3. AI generates complete quiz
4. User modifies specific questions via chat
5. AI adds explanations

---

## 5. Directory Structure
Separation of concerns is strictly enforced.

```text
/quiz-builder-root
├── /backend
│   ├── /app
│   │   ├── /models       # Pydantic Schemas (Quiz, Question, Audit)
│   │   ├── /services     # Business Logic (TimeTravelService, AIService)
│   │   ├── /api          # FastAPI Routes
│   │   └── main.py
│   ├── /tests
│   │   ├── /unit         # Logic tests
│   │   └── /integration  # API tests
│   ├── requirements.txt
│   └── pyproject.toml
│
├── /frontend
│   ├── /src
│   │   ├── /components   # QuizCard, ChatBox, HistorySlider
│   │   ├── /hooks        # useQuizState, useTimeTravel
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
