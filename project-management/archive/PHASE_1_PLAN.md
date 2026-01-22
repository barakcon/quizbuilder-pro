# Phase 1: Manual Quiz Creation - Implementation Plan

**Status:** Ready for Implementation
**Owner:** Software Architect
**Goal:** Enable users to manually create, edit, and delete quizzes with questions
**Last Updated:** 2026-01-14

## Document Updates
- **2026-01-14**: Modified requirements:
  - Removed 95% test coverage requirement (focus on good coverage of critical paths)
  - Simplified docstrings (only when adding significant value)
  - Questions must have exactly 4 options with 1 correct answer
  - Enhanced UI/UX requirements for modern app experience
  - Added reusable UI component library
  - Added validation requirements and API contract alignment
  - Expanded Definition of Done with modern UX criteria
- **2026-01-14**: Critical architecture fixes:
  - UI must pre-populate 4 empty answer slots (no add/delete answer buttons)
  - Answer validation strips whitespace to prevent empty submissions
  - Command payloads use Union types for type safety and API docs
  - Frontend must preserve answer IDs during updates (documented contract)
  - Updated datetime.utcnow() to datetime.now(timezone.utc)

---

## Overview

Phase 1 delivers the core CRUD functionality for quizzes. Users can create quizzes, add questions with multiple-choice answers, edit them, and delete them. All operations are manual (no AI yet) and state is stored in-memory.

**Success Criteria:**
- User creates a quiz with title
- User adds/edits/deletes questions with 4 answers (1 correct)
- Frontend displays quiz in real-time with modern UX
- All backend tests pass with good coverage
- E2E demo scenario works end-to-end

---

## Key Implementation Requirements

### Question Format
- **Exactly 4 answer options** per question (no more, no less)
- **Exactly 1 correct answer** per question
- Validation enforced at both Pydantic model level and command service level
- Clear error messages when validation fails

### Critical Frontend-Backend Contract

**1. Draft State Handling (Critical)**
- **Problem**: Backend requires exactly 4 answers immediately, but incremental UI creation would fail
- **Solution**: Frontend MUST pre-populate new questions with 4 empty answer slots
- **UI Rule**: NO add/delete answer buttons - only edit existing 4 slots
- **Benefit**: User can incrementally type answers without save failures

**2. Answer Validation**
- **Problem**: `min_length=1` allows whitespace-only answers (e.g., spacebar)
- **Solution**: Pydantic validator strips whitespace; empty string after strip = validation error
- **Result**: Prevents invisible/empty answers in UI

**3. Command Type Safety**
- **Problem**: `payload: dict[str, Any]` disables type checking and API documentation
- **Solution**: Use Union types for command payloads (e.g., `AddQuestionPayload | UpdateTitlePayload`)
- **Benefit**: FastAPI auto-generates accurate API docs; IDE autocomplete works

**4. ID Persistence Rule**
- **Problem**: Full answer list replacement loses existing IDs, breaking future analytics
- **Solution**: Frontend MUST preserve and send back existing answer IDs during updates
- **Contract**: If ID is missing, backend generates new UUID (breaking change for analytics)
- **Documentation**: This is a strict API contract requirement

### API Contract Alignment
All domain models must match the API contracts:
- Quiz model structure aligns with OpenAPI spec
- Question model: `text`, `explanation`, `answers` (array of 4)
- Answer model: `id`, `text`, `is_correct` (only 1 true)
- Command pattern for all mutations
- Standard HTTP status codes (201 for create, 204 for delete, 404 for not found)

### Code Style
- Minimal docstrings - only when they add significant value
- Meaningful function and variable names
- Comments only for complex logic or non-obvious decisions
- Clean, readable code over extensive documentation

---

## Implementation Checklist Summary

### Critical Must-Haves (Blocker Issues)

✅ **Fix #1: Draft State**
- Backend: Enforces exactly 4 answers via Pydantic (`min_length=4, max_length=4`)
- Frontend: Pre-populates 4 empty answer slots when creating new question
- Frontend: NO add/delete answer buttons (fixed structure)

✅ **Fix #2: Whitespace Validation**
- Backend: Pydantic validators strip whitespace on Answer.text, Question.text, Quiz.title
- Backend: Raises ValueError if text.strip() is empty
- Frontend: Validates before save, shows inline errors

✅ **Fix #3: Type-Safe Commands**
- Backend: Command payloads use Union types (UpdateTitlePayload | UpdateThemePayload | ...)
- Backend: FastAPI auto-generates accurate API docs
- Backend: Type checking and IDE autocomplete work correctly

✅ **Fix #4: ID Persistence**
- Backend: Answer IDs must remain stable across updates (critical for Phase 2 analytics)
- Frontend: Preserves and sends back existing answer IDs during updates
- Backend: Generates new UUID only if ID is missing (documented contract)

✅ **Fix #5: Datetime Deprecation**
- Backend: Use `datetime.now(timezone.utc)` instead of deprecated `datetime.utcnow()`

---

## 1. Backend Implementation

### 1.1 Data Models (`backend/app/models/`)

**File: `backend/app/models/quiz.py`**

```python
from datetime import datetime, timezone
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, field_validator

class Answer(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    text: str = Field(min_length=1, max_length=200)
    is_correct: bool

    @field_validator('text')
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError('Answer text cannot be empty or whitespace only')
        return stripped

class Question(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    text: str = Field(min_length=1, max_length=500)
    explanation: str | None = Field(None, max_length=1000)
    answers: list[Answer] = Field(min_length=4, max_length=4)

    @field_validator('text')
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError('Question text cannot be empty or whitespace only')
        return stripped

class Quiz(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str = Field(min_length=1, max_length=200)
    theme: str = Field(default="default")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    questions: list[Question] = Field(default_factory=list)

    @field_validator('title')
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError('Quiz title cannot be empty or whitespace only')
        return stripped

class QuizSummary(BaseModel):
    id: UUID
    title: str
    created_at: datetime
    question_count: int

class CreateQuizRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    theme: str = Field(default="default")
```

**File: `backend/app/models/command.py`**

```python
from typing import Annotated, Union
from pydantic import BaseModel, Field
from uuid import UUID

# Typed command payloads for type safety and API documentation
class UpdateTitlePayload(BaseModel):
    title: str

class UpdateThemePayload(BaseModel):
    theme: str

class AddQuestionPayload(BaseModel):
    text: str
    answers: list[dict]  # Will be validated as Answer objects
    explanation: str | None = None

class UpdateQuestionPayload(BaseModel):
    question_id: str
    text: str | None = None
    answers: list[dict] | None = None  # Must preserve existing IDs
    explanation: str | None = None

class DeleteQuestionPayload(BaseModel):
    question_id: str

# Union of all possible payloads
CommandPayload = Annotated[
    Union[
        UpdateTitlePayload,
        UpdateThemePayload,
        AddQuestionPayload,
        UpdateQuestionPayload,
        DeleteQuestionPayload
    ],
    Field(discriminator='action')  # FastAPI will route based on action field
]

class Command(BaseModel):
    action: str
    payload: UpdateTitlePayload | UpdateThemePayload | AddQuestionPayload | UpdateQuestionPayload | DeleteQuestionPayload

class CommandResponse(BaseModel):
    success: bool
    quiz: dict  # Will contain Quiz data
    event_id: UUID
    message: str | None = None
```

### 1.2 Storage Service (`backend/app/services/storage.py`)

```python
from uuid import UUID
from app.models.quiz import Quiz, QuizSummary
from datetime import datetime, timezone

class InMemoryStorage:
    def __init__(self):
        self._quizzes: dict[UUID, Quiz] = {}

    def create_quiz(self, title: str, theme: str = "default") -> Quiz:
        quiz = Quiz(title=title, theme=theme)
        self._quizzes[quiz.id] = quiz
        return quiz

    def get_quiz(self, quiz_id: UUID) -> Quiz | None:
        return self._quizzes.get(quiz_id)

    def list_quizzes(self) -> list[QuizSummary]:
        return [
            QuizSummary(
                id=q.id,
                title=q.title,
                created_at=q.created_at,
                question_count=len(q.questions)
            )
            for q in self._quizzes.values()
        ]

    def update_quiz(self, quiz: Quiz) -> Quiz:
        quiz.updated_at = datetime.now(timezone.utc)
        self._quizzes[quiz.id] = quiz
        return quiz

    def delete_quiz(self, quiz_id: UUID) -> bool:
        if quiz_id in self._quizzes:
            del self._quizzes[quiz_id]
            return True
        return False

storage = InMemoryStorage()
```

### 1.3 Command Service (`backend/app/services/commands.py`)

```python
from uuid import UUID, uuid4
from app.models.quiz import Quiz, Question, Answer
from app.models.command import (
    Command, CommandResponse,
    UpdateTitlePayload, UpdateThemePayload,
    AddQuestionPayload, UpdateQuestionPayload, DeleteQuestionPayload
)
from app.services.storage import storage

class CommandError(Exception):
    pass

def execute_command(quiz_id: UUID, command: Command) -> CommandResponse:
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise CommandError(f"Quiz {quiz_id} not found")

    payload = command.payload

    if command.action == "update_title":
        assert isinstance(payload, UpdateTitlePayload)
        quiz.title = payload.title
        message = "Title updated"

    elif command.action == "update_theme":
        assert isinstance(payload, UpdateThemePayload)
        quiz.theme = payload.theme
        message = "Theme updated"

    elif command.action == "add_question":
        assert isinstance(payload, AddQuestionPayload)
        answers = [Answer(**a) for a in payload.answers]

        # Validate exactly 4 answers with exactly 1 correct
        if len(answers) != 4:
            raise CommandError("Question must have exactly 4 answers")
        correct_count = sum(1 for a in answers if a.is_correct)
        if correct_count != 1:
            raise CommandError("Question must have exactly 1 correct answer")

        question = Question(
            text=payload.text,
            answers=answers,
            explanation=payload.explanation
        )
        quiz.questions.append(question)
        message = "Question added"

    elif command.action == "update_question":
        assert isinstance(payload, UpdateQuestionPayload)
        q_id = UUID(payload.question_id)
        for q in quiz.questions:
            if q.id == q_id:
                if payload.text is not None:
                    q.text = payload.text
                if payload.explanation is not None:
                    q.explanation = payload.explanation
                if payload.answers is not None:
                    # CRITICAL: Frontend must preserve existing answer IDs
                    # If ID is missing, Answer() will generate new UUID (breaking analytics)
                    answers = [Answer(**a) for a in payload.answers]

                    # Validate exactly 4 answers with exactly 1 correct
                    if len(answers) != 4:
                        raise CommandError("Question must have exactly 4 answers")
                    correct_count = sum(1 for a in answers if a.is_correct)
                    if correct_count != 1:
                        raise CommandError("Question must have exactly 1 correct answer")
                    q.answers = answers
                break
        else:
            raise CommandError(f"Question {q_id} not found")
        message = "Question updated"

    elif command.action == "delete_question":
        assert isinstance(payload, DeleteQuestionPayload)
        q_id = UUID(payload.question_id)
        quiz.questions = [q for q in quiz.questions if q.id != q_id]
        message = "Question deleted"

    else:
        raise CommandError(f"Unknown action: {command.action}")

    updated_quiz = storage.update_quiz(quiz)
    event_id = uuid4()

    return CommandResponse(
        success=True,
        quiz=updated_quiz.model_dump(),
        event_id=event_id,
        message=message
    )
```

### 1.4 API Endpoints (`backend/app/api/quizzes.py`)

```python
from fastapi import APIRouter, HTTPException, status
from uuid import UUID
from app.models.quiz import Quiz, QuizSummary, CreateQuizRequest
from app.models.command import Command, CommandResponse
from app.services.storage import storage
from app.services.commands import execute_command, CommandError

router = APIRouter(prefix="/quizzes", tags=["Quizzes"])

@router.post("", response_model=Quiz, status_code=status.HTTP_201_CREATED)
def create_quiz(request: CreateQuizRequest):
    return storage.create_quiz(title=request.title, theme=request.theme)

@router.get("", response_model=dict)
def list_quizzes():
    return {"quizzes": storage.list_quizzes()}

@router.get("/{quiz_id}", response_model=Quiz)
def get_quiz(quiz_id: UUID):
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
    return quiz

@router.post("/{quiz_id}/cmd", response_model=CommandResponse)
def execute_quiz_command(quiz_id: UUID, command: Command):
    try:
        return execute_command(quiz_id, command)
    except CommandError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{quiz_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quiz(quiz_id: UUID):
    if not storage.delete_quiz(quiz_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found"
        )
```

### 1.5 Register Routes (`backend/app/main.py`)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.quizzes import router as quiz_router

app = FastAPI(title="QuizBuilder Pro", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}

app.include_router(quiz_router)
```

---

## 2. Frontend Implementation

### 2.1 API Client (`frontend/src/api/client.ts`)

Update to add quiz operations:

```typescript
const API_BASE = '/api';

export const api = {
  // Existing health check
  health: () => fetch(`${API_BASE}/health`).then(r => r.json()),

  // Quiz operations
  createQuiz: (data: { title: string; theme?: string }) =>
    fetch(`${API_BASE}/quizzes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    }).then(r => r.json()),

  listQuizzes: () =>
    fetch(`${API_BASE}/quizzes`).then(r => r.json()),

  getQuiz: (id: string) =>
    fetch(`${API_BASE}/quizzes/${id}`).then(r => r.json()),

  executeCommand: (quizId: string, command: { action: string; payload: any }) =>
    fetch(`${API_BASE}/quizzes/${quizId}/cmd`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(command),
    }).then(r => r.json()),

  deleteQuiz: (id: string) =>
    fetch(`${API_BASE}/quizzes/${id}`, { method: 'DELETE' }),
};
```

### 2.2 State Management (`frontend/src/store/quizStore.ts`)

```typescript
import { create } from 'zustand';
import { api } from '../api/client';

interface Quiz {
  id: string;
  title: string;
  theme: string;
  created_at: string;
  updated_at: string;
  questions: Question[];
}

interface Question {
  id: string;
  text: string;
  explanation?: string;
  answers: Answer[];
}

interface Answer {
  id: string;
  text: string;
  is_correct: boolean;
}

interface QuizStore {
  quizzes: Quiz[];
  currentQuiz: Quiz | null;
  loading: boolean;

  // Actions
  fetchQuizzes: () => Promise<void>;
  createQuiz: (title: string, theme?: string) => Promise<Quiz>;
  fetchQuiz: (id: string) => Promise<void>;
  executeCommand: (quizId: string, action: string, payload: any) => Promise<void>;
  deleteQuiz: (id: string) => Promise<void>;
}

export const useQuizStore = create<QuizStore>((set, get) => ({
  quizzes: [],
  currentQuiz: null,
  loading: false,

  fetchQuizzes: async () => {
    set({ loading: true });
    const data = await api.listQuizzes();
    set({ quizzes: data.quizzes, loading: false });
  },

  createQuiz: async (title, theme = 'default') => {
    const quiz = await api.createQuiz({ title, theme });
    set({ quizzes: [...get().quizzes, quiz] });
    return quiz;
  },

  fetchQuiz: async (id) => {
    set({ loading: true });
    const quiz = await api.getQuiz(id);
    set({ currentQuiz: quiz, loading: false });
  },

  executeCommand: async (quizId, action, payload) => {
    const response = await api.executeCommand(quizId, { action, payload });
    set({ currentQuiz: response.quiz });
  },

  deleteQuiz: async (id) => {
    await api.deleteQuiz(id);
    set({ quizzes: get().quizzes.filter(q => q.id !== id) });
  },
}));
```

### 2.3 Frontend State Management - Critical Implementation Notes

**Handling New Questions (Draft State Fix):**

When user clicks "Add Question", the frontend must:
1. Generate a temporary question object with 4 empty answer slots:
```typescript
{
  text: "",
  explanation: null,
  answers: [
    { id: crypto.randomUUID(), text: "", is_correct: false },
    { id: crypto.randomUUID(), text: "", is_correct: false },
    { id: crypto.randomUUID(), text: "", is_correct: false },
    { id: crypto.randomUUID(), text: "", is_correct: false }
  ]
}
```
2. Store this in local component state (NOT sent to backend yet)
3. User fills in question text and answer texts incrementally
4. Only when user clicks "Save Question" → validate and send command to backend
5. Validation before save:
   - All answer texts must be non-empty (after trim)
   - Exactly 1 answer marked as correct
   - Question text must be non-empty (after trim)

**Preserving Answer IDs (Update Flow):**

When user edits an existing question:
1. Load question with all answer IDs from backend
2. Store answer IDs in component state
3. When user modifies answer text or correct flag → preserve the ID
4. Send complete answer array back to backend with original IDs intact
5. Backend will use existing IDs (critical for Phase 2 analytics)

**Error Handling:**

Frontend must handle backend validation errors gracefully:
- "Question must have exactly 4 answers" → Should never happen if UI is correct
- "Question must have exactly 1 correct answer" → Show inline error
- "Answer text cannot be empty or whitespace only" → Highlight empty fields

### 2.4 Components - Modern UI/UX Design

**Create: `frontend/src/components/QuizList.tsx`**
Modern quiz library view with:
- Card-based grid layout
- Each card shows: title, question count, created date
- Hover effects and smooth transitions
- Floating action button (FAB) or prominent "Create New Quiz" CTA
- Empty state with illustration when no quizzes exist
- Search/filter bar at top
- Click card to navigate to editor

**Create: `frontend/src/components/QuizEditor.tsx`**
Main editing interface with:
- Clean header with editable quiz title (inline editing)
- Breadcrumb navigation (Home > Quiz Title)
- Action bar: Save indicator (auto-save), Delete, Preview buttons
- Question list with drag-to-reorder functionality
- Floating "Add Question" button
- Question counter (e.g., "5 Questions")

**Create: `frontend/src/components/QuestionCard.tsx`**
Individual question editor with:
- Card design with subtle shadow and border
- Question number badge
- Inline editable question text (click to edit)
- **CRITICAL**: 4 answer slots always visible (pre-populated when creating new question)
- **NO add/delete answer buttons** - fixed 4-answer structure
- Each answer: text input + radio button to mark correct (only 1 selectable)
- Visual indicator for correct answer (green highlight/icon)
- Hover actions: Edit question, Delete question (with confirmation)
- Expandable explanation field (optional)
- Validation feedback:
  - "All 4 answers must have text"
  - "Must select exactly 1 correct answer"
  - Shows inline errors before save attempt

**Create: `frontend/src/components/CreateQuizModal.tsx`**
Polished modal dialog with:
- Centered overlay with backdrop blur
- Form with title input and theme selector
- Theme preview chips (visual theme swatches)
- Primary action button: "Create Quiz"
- Cancel and close options
- Input validation and error states
- Smooth enter/exit animations

**Create: `frontend/src/components/ui/` (Reusable UI Components)**
Modern component library:
- `Button.tsx`: Primary, secondary, danger variants
- `Input.tsx`: Styled text input with validation states
- `Card.tsx`: Reusable card container
- `Modal.tsx`: Base modal wrapper
- `IconButton.tsx`: Icon-only buttons for actions
- `Badge.tsx`: Badges for counts and status

**Design System:**
- Color palette: Primary, secondary, success, danger, neutral tones
- Typography scale: Headings, body, captions
- Spacing system: Consistent padding/margins (4px grid)
- Border radius: Smooth, modern corners
- Shadows: Subtle depth layers
- Transitions: 200-300ms ease curves
- Dark mode ready (theme support)

---

## 3. Testing Strategy

### 3.1 Backend Tests

**Unit Tests (`backend/tests/unit/`)**

`test_models.py`:
- Test Pydantic validation (min/max lengths)
- Test whitespace stripping and validation (Answer, Question, Quiz title)
- Test empty string after strip raises ValueError
- Test UUID generation
- Test datetime defaults use timezone-aware UTC

`test_storage.py`:
- Test CRUD operations
- Test quiz not found scenarios
- Test list returns correct summaries

`test_commands.py`:
- Test all command actions with typed payloads
- Test validation: exactly 4 answers required
- Test validation: exactly 1 correct answer required
- Test validation: whitespace-only text rejected
- Test invalid commands raise errors
- Test question not found scenarios
- Test answer ID preservation on updates (IDs should remain stable)
- Test missing answer ID generates new UUID

**Integration Tests (`backend/tests/integration/`)**

`test_quiz_api.py`:
- Test POST /quizzes creates quiz
- Test GET /quizzes returns list
- Test GET /quizzes/{id} returns quiz
- Test POST /quizzes/{id}/cmd executes commands
- Test DELETE /quizzes/{id} deletes quiz
- Test 404 errors for non-existent quizzes

### 3.2 Frontend Tests

`QuizList.test.tsx`:
- Renders quiz list
- Creates new quiz on button click
- Shows empty state when no quizzes

`QuizEditor.test.tsx`:
- Displays quiz title
- Adds question with 4 pre-populated answer slots
- Validates all 4 answers have text before save
- Validates exactly 1 correct answer selected
- Shows validation errors inline
- Updates question while preserving answer IDs
- Deletes question

`QuestionCard.test.tsx`:
- Renders 4 answer slots (no more, no less)
- NO add/delete answer buttons exist
- Toggles correct answer (radio button behavior)
- Validates empty answers before save
- Preserves answer IDs on edit

---

## 4. Implementation Sequence

### Step 1: Backend Models
1. Create `backend/app/models/quiz.py`
2. Create `backend/app/models/command.py`
3. Write unit tests for models
4. Run: `pytest tests/unit/test_models.py`

### Step 2: Storage Service
1. Create `backend/app/services/storage.py`
2. Write unit tests for storage
3. Run: `pytest tests/unit/test_storage.py`

### Step 3: Command Service
1. Create `backend/app/services/commands.py`
2. Implement all command actions
3. Write unit tests
4. Run: `pytest tests/unit/test_commands.py`

### Step 4: API Endpoints
1. Create `backend/app/api/quizzes.py`
2. Update `backend/app/main.py` to register routes
3. Write integration tests
4. Run: `pytest tests/integration/test_quiz_api.py`
5. Verify coverage of critical paths: `pytest --cov=app`

### Step 5: Frontend API Client
1. Update `frontend/src/api/client.ts`
2. Update `frontend/src/api/types.ts`

### Step 6: State Management
1. Create `frontend/src/store/quizStore.ts`
2. Test in browser console

### Step 7: Frontend Components
1. Create design system:
   - `styles/theme.ts` with color palette, spacing, typography
   - Base UI components: Button, Input, Card, Modal, IconButton, Badge
2. Create `QuizList.tsx` with card grid layout
3. Create `CreateQuizModal.tsx` with polished UI → Test creation flow
4. Create `QuizEditor.tsx` with inline editing → Test loading and editing
5. Create `QuestionCard.tsx` with 4-option layout → Test validation (4 answers, 1 correct)
6. Update `App.tsx` with routing and layout
7. Add empty states and loading indicators

### Step 8: E2E Testing
1. Start backend: `uvicorn app.main:app --reload`
2. Start frontend: `npm run dev`
3. Run through demo scenario:
   - Create "Geography 101" quiz
   - Add question with 4 answer options, mark 1 as correct
   - Verify validation prevents adding question without exactly 1 correct answer
   - Add 2 more questions
   - Edit question text inline
   - Change correct answer
   - Delete a question
   - Verify state updates in real-time

---

## 5. Definition of Done

### Backend ✅
- [ ] All Pydantic models implemented with 4-option question support
- [ ] Whitespace validation on all text fields (Answer, Question, Quiz)
- [ ] Command payloads use Union types (type-safe, documented)
- [ ] In-memory storage service working
- [ ] All API endpoints implemented per OpenAPI spec
- [ ] datetime.now(timezone.utc) used (no deprecated utcnow)
- [ ] Unit tests: good coverage of critical paths
- [ ] Integration tests: all CRUD operations
- [ ] Type checking passes: `mypy app/`
- [ ] All tests pass: `pytest`
- [ ] Validation tests: Exactly 4 answers, exactly 1 correct, whitespace rejection
- [ ] ID preservation tested: Answer IDs remain stable across updates

### Frontend ✅
- [ ] API client with all quiz operations
- [ ] Zustand store for state management
- [ ] Modern quiz list with card grid layout
- [ ] Quiz editor with inline editing and auto-save
- [ ] **CRITICAL**: Question card pre-populates 4 empty answer slots
- [ ] **CRITICAL**: NO add/delete answer buttons (fixed 4-slot structure)
- [ ] **CRITICAL**: Answer IDs preserved during updates (sent back to backend)
- [ ] Question card with 4-option layout and validation
- [ ] Client-side validation before save:
  - All 4 answer texts non-empty (after trim)
  - Exactly 1 correct answer selected
  - Question text non-empty (after trim)
- [ ] Validation error feedback shown inline
- [ ] Polished create quiz modal
- [ ] Reusable UI component library (Button, Input, Card, Modal)
- [ ] Smooth transitions and interactions
- [ ] TypeScript strict mode: no errors
- [ ] Empty states and loading states

### E2E ✅
- [ ] Backend serves on port 8000
- [ ] Frontend serves on port 5173
- [ ] Create quiz → success
- [ ] Add question → 4 empty answer slots pre-populated
- [ ] Verify NO add/delete answer buttons visible
- [ ] Fill in question text and 4 answers incrementally (draft state)
- [ ] Mark 1 answer as correct → validates and saves
- [ ] Edit question → answer IDs preserved in request
- [ ] Verify backend receives same answer IDs on update
- [ ] Try to save with empty answer → validation error shown
- [ ] Try to save with 0 or 2+ correct answers → validation error shown
- [ ] Delete question → removes from UI
- [ ] Delete quiz → removes from list
- [ ] UI is modern and polished
- [ ] Test whitespace-only inputs rejected

---

## 6. File Checklist

### Backend (Create)
- [ ] `backend/app/models/quiz.py`
- [ ] `backend/app/models/command.py`
- [ ] `backend/app/services/storage.py`
- [ ] `backend/app/services/commands.py`
- [ ] `backend/app/api/quizzes.py`
- [ ] `backend/tests/unit/test_models.py`
- [ ] `backend/tests/unit/test_storage.py`
- [ ] `backend/tests/unit/test_commands.py`
- [ ] `backend/tests/integration/test_quiz_api.py`

### Backend (Modify)
- [ ] `backend/app/main.py` (add quiz router)

### Frontend (Create)
- [ ] `frontend/src/store/quizStore.ts`
- [ ] `frontend/src/components/QuizList.tsx`
- [ ] `frontend/src/components/QuizEditor.tsx`
- [ ] `frontend/src/components/QuestionCard.tsx`
- [ ] `frontend/src/components/CreateQuizModal.tsx`
- [ ] `frontend/src/components/ui/Button.tsx`
- [ ] `frontend/src/components/ui/Input.tsx`
- [ ] `frontend/src/components/ui/Card.tsx`
- [ ] `frontend/src/components/ui/Modal.tsx`
- [ ] `frontend/src/components/ui/IconButton.tsx`
- [ ] `frontend/src/components/ui/Badge.tsx`
- [ ] `frontend/src/styles/theme.ts` (design system tokens)

### Frontend (Modify)
- [ ] `frontend/src/api/client.ts` (add quiz methods)
- [ ] `frontend/src/api/types.ts` (add Quiz types with 4-answer support)
- [ ] `frontend/src/App.tsx` (add routing)

---

## 7. Risk Mitigation

**Risk:** Frontend can't connect to backend
- **Mitigation:** Vite proxy already configured in `vite.config.ts`

**Risk:** CORS errors
- **Mitigation:** CORS middleware already configured in backend

**Risk:** UUID parsing errors
- **Mitigation:** Use strict Pydantic UUID type validation

**Risk:** Race conditions in storage
- **Mitigation:** Python GIL protects dict operations (single-user app)

**Risk:** Draft state conflict (user creates question incrementally but backend requires 4 answers immediately)
- **Mitigation:** Frontend pre-populates 4 empty answer slots; NO add/delete buttons; validate before sending to backend

**Risk:** Whitespace-only inputs (empty answers/questions appear in UI)
- **Mitigation:** Pydantic validators strip whitespace and reject empty strings; frontend validates before save

**Risk:** Lost answer IDs breaking Phase 2 analytics
- **Mitigation:** Frontend strictly preserves answer IDs during updates; documented API contract; backend tests verify ID stability

**Risk:** Poor API documentation and type safety with dict[str, Any] payloads
- **Mitigation:** Use Union types for command payloads; FastAPI generates accurate docs; IDE autocomplete works

---

## Next Phase Preview

**Phase 2: Time Travel** will add:
- Audit log storage for all commands
- `/quizzes/{id}/history` endpoint
- `/quizzes/{id}/rollback` endpoint
- History timeline UI component
- Rollback functionality

Phase 1 is architected with this in mind (Command Pattern, event_id in responses).
