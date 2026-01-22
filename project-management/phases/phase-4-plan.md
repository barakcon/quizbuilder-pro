# Phase 4: AI Co-Pilot - Implementation Plan

**Status:** Awaiting approval
**Approach:** Lean MVP first, optimize later

---

## Overview

Add AI-powered quiz generation and editing using AWS Bedrock with Claude 3.5 Sonnet. Users can create quizzes from natural language prompts and iteratively refine them through chat.

## Core Principles

1. **Auto-Apply with Rollback** - AI changes apply immediately, rollback via history
2. **Lean First** - Get it working, optimize costs later based on real usage
3. **Transparent** - Show chat usage (prompts sent), token counts, cost estimates
4. **Graceful Failures** - Clear error messages, no auto-retry
5. **Usage Visibility** - Display number of prompts sent, no limits imposed
6. **Clean Code** - Self-documenting names, docstrings only when needed

---

## Key Features

### 1. Home Screen Generation
- Prominent generation box: "What quiz do you want to create?"
- 10 engaging quick prompts (clickable):
  - "Create a quiz about Ancient Rome's greatest achievements"
  - "Make a beginner-friendly quiz about how the human brain works"
  - "Generate a Python quiz covering loops, functions, and data structures"
  - "Create a quiz on SpaceX and modern space exploration"
  - "Make a fun trivia quiz about 90s movies and TV shows"
  - "Generate a quiz on Marvel Cinematic Universe phases 1-3"
  - "Create a React hooks quiz for intermediate developers"
  - "Generate a quiz on the Renaissance art movement"
  - "Create a quiz about effective time management techniques"
  - "Generate a quiz on digital marketing fundamentals"
- Generate button triggers AI quiz creation
- New quiz appears in "My Quizzes" list

### 2. Chat Panel in Editor (Sancho)
- Left sidebar panel for chat with "Sancho" as the AI assistant
- Quiz view on the right
- Chat history persisted per quiz
- User can ask Sancho to modify quiz
- Changes apply automatically via command pattern
- Sancho's actions marked with 🤖 in history timeline

### 3. Usage Display
**Visible to user:**
- **Prompts sent:** Total count of AI requests (e.g., "15 prompts")
- **Tokens used:** Input/output token counts
- **Estimated cost:** Based on Bedrock pricing
- **Per-quiz stats:** Prompts for this quiz
- **Global stats:** Total across all quizzes

**Important:** Display only, no limits enforced. User can send unlimited prompts.

### 4. Relative Timestamps
- Quiz list shows "5 min ago" instead of full dates
- Switch to dates for older quizzes (>7 days)

---

## System Flow: How It Works

### Flow 1: Generate New Quiz from Home Screen

**User Action:** Types "Create a 10-question quiz about Python loops" → Clicks Generate

**Frontend:**
1. `GenerationBox` component sends prompt to API
2. Shows loading indicator: "Sancho is generating your quiz..."
3. Disables generate button during request

**Backend:**
```
POST /api/chat/generate
├─> AIProvider.generate_quiz(prompt)
├─> Bedrock API call (Claude 3.5 Sonnet)
├─> Parse AI response (JSON with title + questions)
├─> Create new Quiz via storage
├─> Log cost to logs/ai_costs.jsonl
└─> Return Quiz + token usage
```

**Frontend:**
4. Receives new quiz with ID
5. Increments global prompt counter (+1)
6. Adds quiz to store
7. Navigates to quiz editor
8. Shows toast: "Quiz created with 10 questions"

**Result:** New quiz appears in "My Quizzes" list with "Just now" timestamp

---

### Flow 2: Edit Quiz via Chat Panel

**User Action:** Opens quiz editor → Opens chat panel → Types "Make question 3 harder"

**Frontend:**
1. `ChatPanel` sends message to API
2. Adds user message to chat history (optimistic)
3. Shows "Sancho is thinking..." indicator

**Backend:**
```
POST /api/quizzes/{quiz_id}/chat
├─> Get quiz from storage
├─> Get recent chat history (optional: for context)
├─> AIProvider.edit_quiz(quiz, user_message, history)
├─> Bedrock API call with quiz context
├─> Parse AI response (JSON with commands + message)
├─> Execute commands via command pattern:
│   └─> execute_command(quiz_id, command, user_type="ai")
│       ├─> Captures before/after snapshots
│       ├─> Updates quiz
│       └─> Creates audit entry with user_type="ai"
├─> Save chat message to chat history
├─> Log cost to logs/ai_costs.jsonl
└─> Return: AI message + updated quiz + token usage
```

**Frontend:**
4. Receives Sancho's response
5. Adds Sancho's message to chat: "I've made question 3 more challenging"
6. Updates quiz in store (triggers re-render)
7. Increments prompt counter (+1)
8. Shows toast: "Sancho updated question 3"
9. Updates usage stats display

**Result:**
- Quiz updates immediately on right side
- Chat shows conversation on left
- History timeline shows: 🤖 "Sancho updated question 3"
- Usage counter shows: "16 prompts" (was 15)

---

### Flow 3: Rollback AI Change

**User Action:** Opens history timeline → Clicks rollback on AI edit event

**Frontend:**
1. `HistoryPanel` sends rollback request
2. Shows confirmation dialog

**Backend:**
```
POST /api/quizzes/{quiz_id}/rollback
├─> Get audit entry by event_id
├─> Restore snapshot_before
├─> Create new audit entry (action="rollback", user_type="manual")
└─> Return: restored quiz
```

**Frontend:**
3. Updates quiz in store
4. Refreshes history timeline
5. Closes history panel
6. Shows toast: "Quiz rolled back"

**Result:** Quiz reverts to state before Sancho's edit. Rollback appears in history.

---

## Data Flow Summary

```
┌─────────────┐
│   User      │
└──────┬──────┘
       │ "Create quiz about Python"
       ▼
┌─────────────────────────────┐
│  Frontend (React)           │
│  - GenerationBox/ChatPanel  │
│  - Shows loading            │
│  - Increments prompt count  │
└──────┬──────────────────────┘
       │ POST /api/chat/generate or /chat
       ▼
┌─────────────────────────────┐
│  Backend (FastAPI)          │
│  - Receives prompt          │
│  - Calls AI provider        │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  AI Provider (Bedrock)      │
│  - Formats request          │
│  - Calls Claude 3.5 Sonnet  │
│  - Parses response          │
└──────┬──────────────────────┘
       │ Returns commands/quiz
       ▼
┌─────────────────────────────┐
│  Command Executor           │
│  - execute_command()        │
│  - user_type="ai"           │
│  - Creates audit entry      │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  Storage                    │
│  - Updates quiz             │
│  - Saves chat message       │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────────────┐
│  Cost Logger                │
│  - Logs to ai_costs.jsonl   │
│  - Records tokens/cost      │
└──────┬──────────────────────┘
       │ Returns result + tokens
       ▼
┌─────────────────────────────┐
│  Frontend                   │
│  - Updates quiz display     │
│  - Shows AI message in chat │
│  - Updates usage: "17 prompts" │
│  - Shows toast notification │
└─────────────────────────────┘
```

---

## Implementation Plan

### Codebase Cleanup: Remove Theme

**Objective:** Remove unused theme functionality from the entire codebase before adding AI features.

**Backend Changes:**

1. **Remove from Quiz Model** (`backend/app/models/quiz.py`):
   ```python
   # REMOVE this line:
   theme: str = Field(default="default")
   ```

2. **Remove from Audit Model** (`backend/app/models/audit.py`):
   ```python
   # In QuizSnapshot, remove:
   theme: str
   ```

3. **Update Command Model** (`backend/app/models/command.py`):
   - Remove any `UpdateThemePayload` if it exists
   - Remove theme-related actions from command handlers

4. **Remove from Storage** (`backend/app/services/storage.py`):
   - Remove any theme-related methods or references

5. **Update Tests** - Remove theme from:
   - `backend/tests/unit/test_models.py`
   - `backend/tests/unit/test_storage.py`
   - `backend/tests/unit/test_commands.py`
   - `backend/tests/unit/test_audit.py`
   - `backend/tests/integration/test_quiz_api.py`

**Frontend Changes:**

1. **Update Types** (`frontend/src/api/types.ts`):
   ```typescript
   // In Quiz interface, REMOVE:
   theme?: string

   // In CreateQuizRequest, REMOVE:
   theme?: string

   // In QuizSnapshot, REMOVE:
   theme: string
   ```

2. **Remove Theme State** - Check and remove from:
   - `frontend/src/store/quizStore.ts` (if any theme-related state exists)

3. **Remove Theme UI** - Delete any theme selector components (if they exist)

**Verification:**
```bash
# Backend
cd backend
pytest  # All tests should pass

# Frontend
cd frontend
npm run type-check  # 0 errors
npm run build  # Success
```

**Result:** Clean codebase without theme references, ready for AI integration.

---

### Backend AI Foundation

**Create:**
- `backend/app/ai/provider.py` - Protocol interface
- `backend/app/ai/bedrock.py` - AWS Bedrock implementation
- `backend/app/ai/prompts.py` - System prompts
- `backend/app/ai/cost_logger.py` - Cost/token logging
- `backend/tests/unit/test_ai_provider.py` - Unit tests

**Key interfaces:**
```python
class AIProvider(Protocol):
    async def generate_quiz(self, prompt: str) -> dict: ...
    async def edit_quiz(self, quiz: Quiz, message: str) -> dict: ...

class BedrockProvider:
    def __init__(self):
        self.client = boto3.client('bedrock-runtime')
        self.model = "anthropic.claude-3-5-sonnet-20241022-v2:0"

    async def generate_quiz(self, prompt: str) -> dict:
        # Call Bedrock, return parsed JSON
        pass

    async def edit_quiz(self, quiz: Quiz, message: str) -> dict:
        # Call Bedrock with quiz context, return commands
        pass
```

**System Prompts (`backend/app/ai/prompts.py`):**

Define explicit tools/commands available to Sancho:

```python
EDIT_QUIZ_SYSTEM_PROMPT = """You are Sancho, a Quiz Editor Engine.

You can modify quizzes using strictly defined commands. Your available commands are:

1. add_question
   - Adds a new question to the quiz
   - Required: text, answers (array of 4), explanation
   - Each answer must have: text, is_correct (exactly one must be true)

2. update_question
   - Updates an existing question
   - Required: question_id (UUID), at least one field to update
   - Optional fields: text, explanation, answers

3. delete_question
   - Removes a question from the quiz
   - Required: question_id (UUID)

4. update_title
   - Changes the quiz title
   - Required: title (string)

RESPONSE FORMAT:
You must respond with raw JSON only. No markdown formatting. No conversational text.
Start your response with { and end with }.

{
  "message": "Brief message explaining what you did",
  "commands": [
    {
      "action": "add_question",
      "text": "What is Python?",
      "explanation": "Python is a programming language",
      "answers": [
        {"text": "A programming language", "is_correct": true},
        {"text": "A snake", "is_correct": false},
        {"text": "A framework", "is_correct": false},
        {"text": "An IDE", "is_correct": false}
      ]
    }
  ]
}

IMPORTANT RULES:
- Always include exactly 4 answers per question
- Exactly one answer must have is_correct: true
- Use valid UUIDs when updating/deleting (from the quiz context provided)
- If you cannot fulfill the request, return an empty commands array and explain why in the message
"""

GENERATE_QUIZ_SYSTEM_PROMPT = """You are Sancho, a Quiz Generator.

Generate a complete quiz based on the user's prompt.

RESPONSE FORMAT:
You must respond with raw JSON only. No markdown formatting. No conversational text.
Start your response with { and end with }.

{
  "title": "Quiz Title",
  "questions": [
    {
      "text": "Question text?",
      "explanation": "Why this answer is correct",
      "answers": [
        {"text": "Answer 1", "is_correct": true},
        {"text": "Answer 2", "is_correct": false},
        {"text": "Answer 3", "is_correct": false},
        {"text": "Answer 4", "is_correct": false}
      ]
    }
  ]
}

IMPORTANT RULES:
- Generate 5-10 questions unless user specifies otherwise
- Always include exactly 4 answers per question
- Exactly one answer must have is_correct: true
- Make questions clear and educational
- Provide helpful explanations
"""
```

**Setup:**
- Add boto3 to requirements.txt
- Use env vars: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`

---

### Chat API & Storage

**Create:**
- `backend/app/models/chat.py` - Chat message models
- `backend/app/api/chat.py` - Chat endpoints

**Modify:**
- `backend/app/services/storage.py` - Add chat history storage

**Models:**
```python
class ChatMessage(BaseModel):
    id: UUID
    quiz_id: UUID
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    tokens_used: int | None = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    message: str  # AI response
    quiz: Quiz | None  # Updated quiz (None if all commands failed)
    tokens_used: int
    cost_usd: float
    status: str  # "success", "partial", "error"
    errors: list[str] = []  # Command validation errors
```

**Endpoints:**
```python
POST /api/chat/generate
  Body: {"prompt": "Create quiz about Python"}
  Returns: {
    "quiz": {...},
    "tokens_used": 800,
    "cost_usd": 0.012,
    "status": "success",
    "errors": []
  }

POST /api/quizzes/{quiz_id}/chat
  Body: {"message": "Make question 3 harder"}
  Returns: {
    "message": "I've made question 3 more challenging",
    "quiz": {...},  # null if all commands failed
    "tokens_used": 600,
    "cost_usd": 0.009,
    "status": "success",  # "success" | "partial" | "error"
    "errors": []  # ["Command 'delete_question' failed: Question not found"]
  }

GET /api/quizzes/{quiz_id}/chat/history
  Returns: {"messages": [...], "total_prompts": 5}

GET /api/usage/stats
  Returns: {"total_prompts": 42, "total_tokens": 35000, "total_cost": 0.52}
```

---

### Command Integration

**Modify:**
- `backend/app/services/commands.py` - Add `user_type` parameter
- `backend/app/api/chat.py` - Execute commands from AI with `user_type="ai"`

**Flow with Command Validation:**
```python
# In chat endpoint: POST /api/quizzes/{quiz_id}/chat
ai_response = await ai_provider.edit_quiz(quiz, user_message)

# Execute commands with validation error tracking
errors = []
successful_commands = 0

for cmd in ai_response["commands"]:
    try:
        result = execute_command(
            quiz_id=quiz_id,
            command=Command(payload=cmd),
            user_type="ai"  # Mark as AI action
        )
        successful_commands += 1
    except ValidationError as e:
        # Command failed validation (e.g., question_id doesn't exist)
        errors.append(f"Command '{cmd['action']}' failed: {str(e)}")
    except Exception as e:
        # Unexpected error
        errors.append(f"Command '{cmd['action']}' error: {str(e)}")

# Determine response status
if successful_commands == len(ai_response["commands"]) and not errors:
    status = "success"
elif successful_commands > 0:
    status = "partial"  # Some commands succeeded
else:
    status = "error"  # All commands failed

# Return updated quiz and error info
updated_quiz = storage.get_quiz(quiz_id)

return ChatResponse(
    message=ai_response["message"],
    quiz=updated_quiz if successful_commands > 0 else None,
    tokens_used=ai_response["tokens_used"],
    cost_usd=ai_response["cost_usd"],
    status=status,
    errors=errors
)
```

**Frontend Handling:**
```typescript
// In ChatPanel.tsx
const response = await apiClient.chat(quizId, message);

if (response.status === "success") {
  showToast("✅ " + response.message);
} else if (response.status === "partial") {
  showToast("⚠️ " + response.message + " (Some commands failed)", "warning");
  console.error("Command errors:", response.errors);
} else if (response.status === "error") {
  showToast("❌ Failed: " + response.errors.join(", "), "error");
}

// Always update quiz if available
if (response.quiz) {
  updateQuiz(response.quiz);
}
```

**Result:**
- All successful AI changes appear in history with 🤖 icon
- Failed commands are logged but don't create audit entries
- UI shows appropriate success/warning/error feedback

---

### Home Screen UI

**Create:**
- `frontend/src/components/GenerationBox.tsx` - Main generation UI
- `frontend/src/components/QuickPrompts.tsx` - Clickable prompts

**Modify:**
- `frontend/src/pages/Home.tsx` - Add generation box above quiz list
- `frontend/src/store/quizStore.ts` - Add `generateQuiz()` action
- `frontend/src/store/usageStore.ts` (NEW) - Track prompt counts

**Usage Store:**
```typescript
interface UsageStore {
  totalPrompts: number
  totalTokens: number
  totalCost: number
  incrementPrompts: () => void
  addTokens: (input: number, output: number) => void
  fetchStats: () => Promise<void>
}
```

---

### Chat Panel & Question Navigation UI

**Create:**
- `frontend/src/components/ChatPanel.tsx` - Chat sidebar (350px left)
- `frontend/src/components/ChatMessage.tsx` - Message bubbles
- `frontend/src/components/ChatInput.tsx` - Input with send button
- `frontend/src/components/QuestionNav.tsx` - Question navigation panel (240px middle)
- `frontend/src/components/QuestionNavItem.tsx` - Individual nav items
- `frontend/src/store/chatStore.ts` - Chat state management

**Modify:**
- `frontend/src/components/QuizEditor.tsx` - Integrate three-panel layout

**Key Implementations:**

**1. Change Highlight Animation:**
```typescript
// QuestionNav.tsx
export function QuestionNav({ questions, activeQuestionId }) {
  const [highlightedQuestions, setHighlightedQuestions] = useState<Set<string>>(new Set());

  // Listen for quiz updates from AI
  useEffect(() => {
    const unsubscribe = quizStore.subscribe((state) => {
      if (state.lastModifiedQuestionId) {
        // Add to highlighted set
        setHighlightedQuestions(prev => new Set(prev).add(state.lastModifiedQuestionId));

        // Remove after 1.5s
        setTimeout(() => {
          setHighlightedQuestions(prev => {
            const next = new Set(prev);
            next.delete(state.lastModifiedQuestionId);
            return next;
          });
        }, 1500);
      }
    });
    return unsubscribe;
  }, []);

  return (
    <div>
      {questions.map(q => (
        <QuestionNavItem
          key={q.id}
          question={q}
          isActive={q.id === activeQuestionId}
          isHighlighted={highlightedQuestions.has(q.id)}
        />
      ))}
    </div>
  );
}
```

**2. Visual States:**
```tsx
// QuestionNavItem.tsx
<div
  className={cn(
    'nav-item',
    isActive && 'active',
    isAIModified && 'ai-modified',
    isHighlighted && 'just-changed'  // Yellow pulse animation
  )}
  onClick={handleNavigation}
>
  <div className="nav-item-content">
    <div className="nav-item-header">
      <span className="nav-item-number">Question {index + 1}</span>
      {isAIModified && (
        <span className="nav-item-ai-badge" title="Generated by AI">ℹ️</span>
      )}
    </div>
    <div className="nav-item-text">{questionPreview}</div>
  </div>
</div>
```

**CSS Animations:**
```css
.just-changed {
  animation: highlightPulse 1.5s ease-out;
}

@keyframes highlightPulse {
  0% { background: #fef3c7; border-color: #fbbf24; transform: scale(1.02); }
  50% { background: #fef3c7; border-color: #fbbf24; }
  100% { background: white; border-color: #e5e7eb; transform: scale(1); }
}

.nav-item-ai-badge {
  color: #9ca3af;
  font-size: 0.75rem;
  cursor: help;
  opacity: 0.6;
  transition: opacity 0.2s;
}

.nav-item-ai-badge:hover {
  opacity: 1;
}
```

**Layout (Three-Panel Design):**
```
┌─────────────────────────────────────────────────────────┐
│ [☰] Python Quiz             [💬] [📜] [🔙]              │
├──────────┬──────────┬───────────────────────────────────┤
│ CHAT (L) │ NAV (M)  │ QUIZ EDITOR (R)                   │
│ 350px    │ 240px    │ Flexible                          │
│          │          │                                   │
│ User:    │ Q1       │ Question 1: What is...?           │
│ Add 3    │ [active] │ ☑ Lists                           │
│          │ Q2       │ ☐ Tuples                          │
│ AI: ✅   │ Q3 ℹ️     │ ☐ Sets                            │
│ Added 3  │ Q4       │ ☐ Dicts                           │
│ questions│ Q5 ℹ️     │                                   │
│          │ Q6 ℹ️     │ Question 2: ...                   │
│ User:    │ Q7 ℹ️     │                                   │
│ Make Q3  │ Q8       │                                   │
│ harder   │          │                                   │
│          │          │ [+ Add Question]                  │
│ AI: ✅   │          │                                   │
│ Updated  │          │                                   │
│ Q3       │          │                                   │
│          │          │                                   │
│ [Type...]│          │                                   │
├──────────┴──────────┴───────────────────────────────────┤
│ 5 prompts • 3.2K tokens • ~$0.06                        │
└─────────────────────────────────────────────────────────┘
```

**Navigation Panel Features:**
- **Question List:** Shows all questions (1-N) with preview text (first 2 lines)
- **Active Indicator:** Currently viewing question highlighted (blue border + background)
- **Subtle AI Indicator:** AI-modified questions show small info icon (ℹ️) with hover tooltip "Generated by AI"
- **Click Navigation:** Click any question to jump to it (smooth scroll)
- **Change Highlight:** Questions briefly highlight (yellow pulse) when added/modified by AI
- **Header:** Shows total count: "Questions (8)"

**Interaction Details:**
- Click any question to navigate to it in the editor
- Smooth scroll animation to target question
- When AI adds/modifies question → 1.5s yellow highlight animation
- Hover over ℹ️ icon to see "Generated by AI" tooltip
- Subtle, non-intrusive AI indicators

---

### Usage Display & Timestamps

**Create:**
- `frontend/src/components/UsageStats.tsx` - Stats display component
- `frontend/src/utils/time.ts` - Relative time formatting

**Modify:**
- `frontend/src/components/QuizList.tsx` - Show relative timestamps
- `frontend/src/components/ChatPanel.tsx` - Add usage stats footer
- `frontend/src/pages/Home.tsx` - Add global usage display

**Usage Display Examples:**
```
Chat Panel Footer:
  "5 prompts • 3.2K tokens • ~$0.06"

Global Stats (Home):
  "📊 Total: 42 prompts sent • 35K tokens • ~$0.52"

Per-Quiz Stats (Editor):
  "This quiz: 8 prompts"
```

**Relative Time:**
```typescript
function getRelativeTime(date: Date): string {
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)

  if (diffMins < 1) return "Just now"
  if (diffMins < 60) return `${diffMins} min ago`
  if (diffMins < 1440) return `${Math.floor(diffMins/60)} hours ago`
  if (diffMins < 10080) return `${Math.floor(diffMins/1440)} days ago`
  return date.toLocaleDateString()
}
```

---

### Testing & Polish

**Integration Tests:**
```python
def test_generate_quiz_from_prompt():
    response = client.post("/api/chat/generate",
                          json={"prompt": "Create Python quiz"})
    assert response.status_code == 200
    quiz = response.json()["quiz"]
    assert len(quiz["questions"]) > 0

def test_edit_quiz_via_chat():
    quiz_id = create_test_quiz()
    response = client.post(f"/api/quizzes/{quiz_id}/chat",
                          json={"message": "Add a question"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["errors"] == []
    # Verify command executed with user_type="ai"
    history = client.get(f"/api/quizzes/{quiz_id}/history").json()
    assert history["events"][0]["user_type"] == "ai"

def test_chat_with_invalid_command():
    """Test that invalid commands return error status"""
    quiz_id = create_test_quiz()

    # Mock AI response with invalid question_id
    with mock.patch('app.ai.bedrock.BedrockProvider.edit_quiz') as mock_ai:
        mock_ai.return_value = {
            "message": "I tried to update question 99",
            "commands": [
                {"action": "update_question", "question_id": "invalid-uuid", "text": "New text"}
            ],
            "tokens_used": 500,
            "cost_usd": 0.008
        }

        response = client.post(f"/api/quizzes/{quiz_id}/chat",
                              json={"message": "Update question 99"})

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "error"  # All commands failed
        assert len(data["errors"]) > 0
        assert "invalid-uuid" in data["errors"][0] or "not found" in data["errors"][0].lower()
        assert data["quiz"] is None  # No quiz update on full failure

def test_chat_with_partial_failure():
    """Test that partial command failures return partial status"""
    quiz_id = create_test_quiz_with_3_questions()
    questions = client.get(f"/api/quizzes/{quiz_id}").json()["questions"]
    valid_id = questions[0]["id"]

    # Mock AI response with one valid, one invalid command
    with mock.patch('app.ai.bedrock.BedrockProvider.edit_quiz') as mock_ai:
        mock_ai.return_value = {
            "message": "I updated questions",
            "commands": [
                {"action": "update_question", "question_id": valid_id, "text": "Updated"},
                {"action": "delete_question", "question_id": "invalid-uuid"}
            ],
            "tokens_used": 600,
            "cost_usd": 0.009
        }

        response = client.post(f"/api/quizzes/{quiz_id}/chat",
                              json={"message": "Update questions"})

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "partial"  # Some succeeded, some failed
        assert len(data["errors"]) == 1  # One error
        assert data["quiz"] is not None  # Quiz updated for successful command
```

**Frontend Tests:**
```typescript
// Test highlight animation
describe('Question highlight on change', () => {
  it('highlights question when AI modifies it', async () => {
    const { getByTestId } = render(<QuestionNav questions={mockQuestions} />);

    // Simulate AI modification
    act(() => {
      quizStore.setState({ lastModifiedQuestionId: 'q2' });
    });

    const q2 = getByTestId('nav-item-q2');
    expect(q2).toHaveClass('just-changed');

    // Wait for animation to complete
    await waitFor(() => {
      expect(q2).not.toHaveClass('just-changed');
    }, { timeout: 2000 });
  });
});

// Test AI indicator display
describe('AI indicator', () => {
  it('shows subtle info icon for AI-modified questions', () => {
    const { getByTitle } = render(<QuestionNavItem question={aiModifiedQuestion} />);
    const indicator = getByTitle('Generated by AI');
    expect(indicator).toHaveTextContent('ℹ️');
  });
});

// Test error handling in chat
describe('ChatPanel error handling', () => {
  it('shows error toast when all commands fail', async () => {
    const mockResponse = {
      message: "I tried to update",
      quiz: null,
      tokens_used: 500,
      cost_usd: 0.008,
      status: "error",
      errors: ["Command 'update_question' failed: Question not found"]
    };

    mockApiClient.chat.mockResolvedValue(mockResponse);

    const { getByPlaceholderText } = render(<ChatPanel quizId="quiz-1" />);
    const input = getByPlaceholderText('Ask Sancho to modify your quiz...');

    fireEvent.change(input, { target: { value: 'Update question 99' } });
    fireEvent.submit(input.closest('form'));

    await waitFor(() => {
      expect(mockShowToast).toHaveBeenCalledWith(
        expect.stringContaining('Failed'),
        'error'
      );
    });
  });

  it('shows warning toast for partial success', async () => {
    const mockResponse = {
      message: "Updated one question",
      quiz: mockQuizData,
      tokens_used: 600,
      cost_usd: 0.009,
      status: "partial",
      errors: ["Command 'delete_question' failed: Question not found"]
    };

    mockApiClient.chat.mockResolvedValue(mockResponse);

    const { getByPlaceholderText } = render(<ChatPanel quizId="quiz-1" />);
    const input = getByPlaceholderText('Ask Sancho to modify your quiz...');

    fireEvent.change(input, { target: { value: 'Update and delete' } });
    fireEvent.submit(input.closest('form'));

    await waitFor(() => {
      expect(mockShowToast).toHaveBeenCalledWith(
        expect.stringContaining('Some commands failed'),
        'warning'
      );
      expect(mockUpdateQuiz).toHaveBeenCalledWith(mockQuizData);
    });
  });
});
```

**Error Handling:**
- Bedrock API failures → Clear error message
- Invalid AI responses → Fallback message
- Command validation errors → Return status="error" or "partial" with error details
- Network timeouts → Retry once, then fail gracefully
- Rate limits → Show clear error, don't auto-retry

**Polish:**
- Loading indicators during AI calls
- Optimistic UI for chat messages
- Toast notifications with status-based styling:
  - Success: "✅ Sancho updated question 3"
  - Partial: "⚠️ Sancho updated question 3 (Some commands failed)"
  - Error: "❌ Failed: Question not found"
- Smooth animations for chat panel and highlights
- Subtle AI indicators with hover tooltips

---

### Automated Testing Plan

**Philosophy:** All tests are automated. No manual testing. AI calls are mocked by default to keep tests fast and free.

---

#### Unit Tests (Mocked AI)

**AI Provider Tests** (`backend/tests/unit/test_ai_provider.py`):

```python
import pytest
from unittest.mock import Mock, patch
from app.ai.bedrock import BedrockProvider
from app.models.quiz import Quiz, Question, Answer

def test_clean_json_response():
    """Test JSON cleaning removes markdown and extra text"""
    provider = BedrockProvider()

    # Test markdown backticks
    raw = '```json\n{"title": "Test"}\n```'
    cleaned = provider.clean_json_response(raw)
    assert cleaned == '{"title": "Test"}'

    # Test conversational prefix
    raw = 'Here is the JSON:\n{"title": "Test"}'
    cleaned = provider.clean_json_response(raw)
    assert cleaned == '{"title": "Test"}'

    # Test both prefix and suffix
    raw = 'Sure! ```json\n{"title": "Test"}\n``` Hope this helps!'
    cleaned = provider.clean_json_response(raw)
    assert cleaned == '{"title": "Test"}'

def test_generate_quiz_formats_prompt_correctly():
    """Test that generate_quiz sends correct prompt to Bedrock"""
    provider = BedrockProvider()

    with patch.object(provider.client, 'invoke_model') as mock_invoke:
        mock_invoke.return_value = {
            'body': Mock(read=lambda: b'{"title": "Python Quiz", "questions": []}')
        }

        result = provider.generate_quiz("Create a Python quiz")

        # Verify invoke was called
        assert mock_invoke.called

        # Verify request includes system prompt and user message
        call_args = mock_invoke.call_args[1]
        body = json.loads(call_args['body'])

        assert body['system'] == GENERATE_QUIZ_SYSTEM_PROMPT
        assert "Create a Python quiz" in body['messages'][0]['content']

def test_edit_quiz_sends_full_context():
    """Test that edit_quiz sends complete quiz state to AI"""
    provider = BedrockProvider()

    quiz = Quiz(
        id=uuid4(),
        title="Python Quiz",
        questions=[
            Question(
                id=uuid4(),
                text="What is Python?",
                answers=[
                    Answer(text="A language", is_correct=True),
                    Answer(text="A snake", is_correct=False),
                    Answer(text="A tool", is_correct=False),
                    Answer(text="A framework", is_correct=False)
                ]
            )
        ]
    )

    with patch.object(provider.client, 'invoke_model') as mock_invoke:
        mock_invoke.return_value = {
            'body': Mock(read=lambda: b'{"message": "Done", "commands": []}')
        }

        result = provider.edit_quiz(quiz, "Make it harder")

        # Verify quiz context was sent
        call_args = mock_invoke.call_args[1]
        body = json.loads(call_args['body'])
        message_content = body['messages'][0]['content']

        # Verify full quiz serialization is in the message
        assert "Python Quiz" in message_content
        assert "What is Python?" in message_content
        assert quiz.id.hex in message_content or str(quiz.id) in message_content

def test_handles_malformed_json():
    """Test that provider handles malformed AI responses gracefully"""
    provider = BedrockProvider()

    with patch.object(provider.client, 'invoke_model') as mock_invoke:
        # Return invalid JSON
        mock_invoke.return_value = {
            'body': Mock(read=lambda: b'This is not JSON at all')
        }

        with pytest.raises(ValueError, match="Invalid JSON"):
            provider.generate_quiz("Create quiz")
```

---

#### Integration Tests (Mocked AI)

**Chat Endpoint Tests** (`backend/tests/integration/test_ai_chat.py`):

```python
import pytest
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def mock_ai_provider():
    """Mock AI provider for all tests"""
    with patch('app.api.chat.ai_provider') as mock:
        yield mock

def test_generate_quiz_e2e(mock_ai_provider):
    """E2E: Generate quiz from prompt"""
    # Mock AI response
    mock_ai_provider.generate_quiz.return_value = {
        "title": "Python Basics",
        "questions": [
            {
                "text": "What is Python?",
                "explanation": "Python is a programming language",
                "answers": [
                    {"text": "A language", "is_correct": True},
                    {"text": "A snake", "is_correct": False},
                    {"text": "A tool", "is_correct": False},
                    {"text": "A framework", "is_correct": False}
                ]
            }
        ],
        "tokens_used": 500,
        "cost_usd": 0.008
    }

    # Generate quiz
    response = client.post("/api/chat/generate", json={
        "prompt": "Create a Python basics quiz"
    })

    assert response.status_code == 200
    data = response.json()

    # Verify response structure
    assert data["status"] == "success"
    assert data["quiz"]["title"] == "Python Basics"
    assert len(data["quiz"]["questions"]) == 1
    assert data["tokens_used"] == 500

    # Verify AI provider was called with correct prompt
    mock_ai_provider.generate_quiz.assert_called_once_with(
        "Create a Python basics quiz"
    )

def test_chat_edit_sends_quiz_context(mock_ai_provider):
    """E2E: Verify chat endpoint sends full quiz context to AI"""
    # Create a quiz first
    create_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = create_response.json()["id"]

    # Add a question
    client.post(f"/api/quizzes/{quiz_id}/cmd", json={
        "payload": {
            "action": "add_question",
            "text": "Original question?",
            "answers": [
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False}
            ]
        }
    })

    # Mock AI edit response
    mock_ai_provider.edit_quiz.return_value = {
        "message": "I made it harder",
        "commands": [
            {
                "action": "update_question",
                "question_id": "will-be-ignored-in-mock",
                "text": "Updated question?"
            }
        ],
        "tokens_used": 600,
        "cost_usd": 0.009
    }

    # Send chat message
    response = client.post(f"/api/quizzes/{quiz_id}/chat", json={
        "message": "Make the question harder"
    })

    assert response.status_code == 200

    # Verify AI provider received full quiz context
    call_args = mock_ai_provider.edit_quiz.call_args
    quiz_arg = call_args[0][0]  # First positional argument
    message_arg = call_args[0][1]  # Second positional argument

    assert quiz_arg.title == "Test Quiz"
    assert len(quiz_arg.questions) == 1
    assert quiz_arg.questions[0].text == "Original question?"
    assert message_arg == "Make the question harder"

def test_chat_handles_invalid_commands(mock_ai_provider):
    """E2E: Test error handling when AI returns invalid commands"""
    # Create quiz
    create_response = client.post("/api/quizzes", json={"title": "Test"})
    quiz_id = create_response.json()["id"]

    # Mock AI returning command with invalid question_id
    mock_ai_provider.edit_quiz.return_value = {
        "message": "I tried to update",
        "commands": [
            {
                "action": "update_question",
                "question_id": "00000000-0000-0000-0000-000000000000",  # Doesn't exist
                "text": "New text"
            }
        ],
        "tokens_used": 500,
        "cost_usd": 0.008
    }

    response = client.post(f"/api/quizzes/{quiz_id}/chat", json={
        "message": "Update question 99"
    })

    assert response.status_code == 200
    data = response.json()

    # Verify error status
    assert data["status"] == "error"
    assert len(data["errors"]) > 0
    assert data["quiz"] is None

def test_chat_partial_success(mock_ai_provider):
    """E2E: Test partial success when some commands succeed, some fail"""
    # Create quiz with one question
    create_response = client.post("/api/quizzes", json={"title": "Test"})
    quiz_id = create_response.json()["id"]

    add_response = client.post(f"/api/quizzes/{quiz_id}/cmd", json={
        "payload": {
            "action": "add_question",
            "text": "Question 1?",
            "answers": [
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False}
            ]
        }
    })
    question_id = add_response.json()["quiz"]["questions"][0]["id"]

    # Mock AI with one valid, one invalid command
    mock_ai_provider.edit_quiz.return_value = {
        "message": "Made changes",
        "commands": [
            {
                "action": "update_question",
                "question_id": question_id,
                "text": "Updated question?"
            },
            {
                "action": "delete_question",
                "question_id": "00000000-0000-0000-0000-000000000000"  # Invalid
            }
        ],
        "tokens_used": 700,
        "cost_usd": 0.010
    }

    response = client.post(f"/api/quizzes/{quiz_id}/chat", json={
        "message": "Update and delete"
    })

    assert response.status_code == 200
    data = response.json()

    # Verify partial success
    assert data["status"] == "partial"
    assert len(data["errors"]) == 1
    assert data["quiz"] is not None
    assert data["quiz"]["questions"][0]["text"] == "Updated question?"
```

---

#### E2E Tests with Real AI (Optional, Gated)

**Real AI Tests** (`backend/tests/e2e/test_real_ai.py`):

```python
"""
E2E tests with real AI calls.

These tests use Claude 3 Haiku (cheapest model) and are ONLY run when:
  ENABLE_REAL_AI_TESTS=true pytest backend/tests/e2e/

Cost: ~$0.001-0.002 per test run (entire suite)
"""

import pytest
import os
from fastapi.testclient import TestClient
from app.main import app

# Skip all tests in this file unless explicitly enabled
pytestmark = pytest.mark.skipif(
    os.getenv("ENABLE_REAL_AI_TESTS") != "true",
    reason="Real AI tests are disabled. Run with ENABLE_REAL_AI_TESTS=true to enable"
)

client = TestClient(app)

@pytest.fixture(scope="module")
def real_ai_provider():
    """Use real Bedrock provider with Haiku model"""
    from app.ai.bedrock import BedrockProvider

    # Override with cheapest model for testing
    provider = BedrockProvider()
    provider.model = "anthropic.claude-3-haiku-20240307-v1:0"
    return provider

def test_real_ai_generate_simple_quiz(real_ai_provider):
    """Test real AI can generate a simple quiz"""
    # Use simple prompt to minimize tokens
    result = real_ai_provider.generate_quiz("Create a 2-question quiz about colors")

    # Verify structure
    assert "title" in result
    assert "questions" in result
    assert len(result["questions"]) >= 1  # AI might generate 1-3 questions

    # Verify question structure
    question = result["questions"][0]
    assert "text" in question
    assert "answers" in question
    assert len(question["answers"]) == 4

    # Verify exactly one correct answer
    correct_count = sum(1 for a in question["answers"] if a["is_correct"])
    assert correct_count == 1, "Must have exactly one correct answer"

def test_real_ai_edit_quiz(real_ai_provider):
    """Test real AI can edit an existing quiz"""
    from app.models.quiz import Quiz, Question, Answer
    from uuid import uuid4

    # Create minimal quiz
    quiz = Quiz(
        id=uuid4(),
        title="Colors",
        questions=[
            Question(
                id=uuid4(),
                text="What is red?",
                answers=[
                    Answer(text="A color", is_correct=True),
                    Answer(text="A number", is_correct=False),
                    Answer(text="A shape", is_correct=False),
                    Answer(text="A sound", is_correct=False)
                ]
            )
        ]
    )

    # Ask AI to add one question
    result = real_ai_provider.edit_quiz(quiz, "Add one question about blue")

    # Verify response structure
    assert "message" in result
    assert "commands" in result
    assert len(result["commands"]) >= 1

    # Verify command structure
    command = result["commands"][0]
    assert command["action"] in ["add_question", "update_question", "update_title"]

    if command["action"] == "add_question":
        assert "text" in command
        assert "answers" in command
        assert len(command["answers"]) == 4

def test_real_ai_handles_simple_edit(real_ai_provider):
    """Test real AI can handle a simple title change"""
    from app.models.quiz import Quiz
    from uuid import uuid4

    quiz = Quiz(id=uuid4(), title="Old Title", questions=[])

    result = real_ai_provider.edit_quiz(quiz, "Change title to 'New Title'")

    assert "commands" in result
    # AI should generate update_title command
    title_commands = [c for c in result["commands"] if c["action"] == "update_title"]
    assert len(title_commands) >= 1
    assert "New Title" in title_commands[0].get("title", "")

def test_real_ai_json_is_parseable(real_ai_provider):
    """Test that real AI returns parseable JSON"""
    import json

    # Get raw response
    result = real_ai_provider.generate_quiz("Create 1 quiz question about Python")

    # Should be able to serialize/deserialize
    json_str = json.dumps(result)
    parsed = json.loads(json_str)

    assert parsed == result
```

**pytest Configuration** (`backend/pytest.ini`):

```ini
[pytest]
markers =
    unit: Unit tests (fast, mocked)
    integration: Integration tests (mocked AI)
    e2e: E2E tests with real AI (requires ENABLE_REAL_AI_TESTS=true)

# Default: run unit and integration only
addopts = -v -m "not e2e"
```

**Run Commands:**

```bash
# Fast tests (no AI calls, no cost)
pytest backend/tests/

# Include E2E with real AI (costs ~$0.001)
ENABLE_REAL_AI_TESTS=true pytest backend/tests/e2e/

# Only unit tests
pytest -m unit backend/tests/

# Only integration tests
pytest -m integration backend/tests/
```

---

#### Frontend Tests (Mocked API)

**Chat Component Tests** (`frontend/src/components/__tests__/ChatPanel.test.tsx`):

```typescript
import { render, fireEvent, waitFor } from '@testing-library/react';
import { ChatPanel } from '../ChatPanel';
import { apiClient } from '../../api/client';

jest.mock('../../api/client');

describe('ChatPanel - AI Integration', () => {
  it('sends message with quiz context', async () => {
    const mockChat = jest.fn().mockResolvedValue({
      message: "I've updated the quiz",
      quiz: mockQuizData,
      tokens_used: 600,
      cost_usd: 0.009,
      status: "success",
      errors: []
    });

    (apiClient.chat as jest.Mock) = mockChat;

    const { getByPlaceholderText, getByRole } = render(
      <ChatPanel quizId="quiz-1" />
    );

    const input = getByPlaceholderText('Ask Sancho to modify your quiz...');
    fireEvent.change(input, { target: { value: 'Add a question' } });

    const sendButton = getByRole('button', { name: /send/i });
    fireEvent.click(sendButton);

    await waitFor(() => {
      expect(mockChat).toHaveBeenCalledWith('quiz-1', 'Add a question');
    });
  });

  it('displays error when AI returns error status', async () => {
    (apiClient.chat as jest.Mock).mockResolvedValue({
      message: "Failed to update",
      quiz: null,
      tokens_used: 500,
      cost_usd: 0.008,
      status: "error",
      errors: ["Command failed: Question not found"]
    });

    const { getByPlaceholderText, getByText } = render(
      <ChatPanel quizId="quiz-1" />
    );

    const input = getByPlaceholderText('Ask Sancho to modify your quiz...');
    fireEvent.change(input, { target: { value: 'Update question 99' } });
    fireEvent.submit(input.closest('form'));

    await waitFor(() => {
      expect(getByText(/Failed/i)).toBeInTheDocument();
    });
  });
});
```

---

#### Test Coverage Requirements

**Minimum Coverage: 95%**

Coverage must include:
- ✅ AI provider JSON cleaning
- ✅ AI provider sends correct context (quiz state)
- ✅ AI provider sends correct system prompts
- ✅ Chat endpoint executes AI commands
- ✅ Command validation catches invalid AI commands
- ✅ Error handling for malformed JSON
- ✅ Error handling for invalid commands
- ✅ Status tracking (success/partial/error)
- ✅ Frontend displays correct error messages

**Coverage Report:**
```bash
cd backend
pytest --cov=app --cov-report=html --cov-report=term-missing
# Open htmlcov/index.html
```

---

#### Test Execution Scripts

**Note:** Create root-level test scripts for consistency. These will be used both locally and in CI (when added in the future).

**Create:** `test.sh` (root level)

```bash
#!/bin/bash
set -e

echo "================================================"
echo "Running QuizBuilder Pro Test Suite"
echo "================================================"

# Backend tests (mocked AI, no cost)
echo ""
echo "→ Running backend tests (mocked AI)..."
cd backend
pytest --cov=app --cov-report=term-missing --cov-report=html
coverage report --fail-under=95
cd ..

# Frontend type check
echo ""
echo "→ Running frontend type check..."
cd frontend
npm run type-check
cd ..

# Frontend tests
echo ""
echo "→ Running frontend tests..."
cd frontend
npm test -- --watchAll=false
cd ..

echo ""
echo "================================================"
echo "✅ All tests passed!"
echo "================================================"
echo "Coverage report: backend/htmlcov/index.html"
```

**Create:** `test-with-ai.sh` (root level)

```bash
#!/bin/bash
set -e

echo "================================================"
echo "Running QuizBuilder Pro Test Suite (with Real AI)"
echo "================================================"
echo "⚠️  This will make real AI calls and cost ~$0.001"
echo ""

# Check for AWS credentials
if [ -z "$AWS_ACCESS_KEY_ID" ]; then
    echo "❌ Error: AWS_ACCESS_KEY_ID not set"
    exit 1
fi

# Run standard tests first
echo "→ Running standard tests (mocked AI)..."
./test.sh

# Run E2E with real AI
echo ""
echo "→ Running E2E tests with real AI (Haiku)..."
cd backend
ENABLE_REAL_AI_TESTS=true pytest tests/e2e/ -v
cd ..

echo ""
echo "================================================"
echo "✅ All tests passed (including real AI)!"
echo "================================================"
```

**Make scripts executable:**
```bash
chmod +x test.sh test-with-ai.sh
```

**Usage:**
```bash
# Fast tests (default, recommended)
./test.sh

# Before major releases (includes real AI)
./test-with-ai.sh
```

**Future CI Integration:**
When CI/CD is added later, the CI pipeline will simply call:
- `./test.sh` for pull requests (fast, free)
- `./test-with-ai.sh` for releases (comprehensive, minimal cost)

---

### Documentation

- Update `PHASE_4_COMPLETE.md`
- Test coverage report (target: 95%+)
- API documentation update
- Update `ROADMAP.md`

---

## Technical Details

### AWS Bedrock Configuration

**Environment Variables:**
```bash
export AWS_ACCESS_KEY_ID="your_key"
export AWS_SECRET_ACCESS_KEY="your_secret"
export AWS_DEFAULT_REGION="us-east-1"
```

**Model:** `anthropic.claude-3-5-sonnet-20241022-v2:0`

**Pricing:**
- Input: $0.003 per 1K tokens
- Output: $0.015 per 1K tokens
- Typical request: ~$0.02

### Cost Logging Format

Every API call logged to `logs/ai_costs.jsonl`:
```json
{
  "timestamp": "2026-01-16T15:30:00Z",
  "model": "anthropic.claude-3-5-sonnet-20241022-v2:0",
  "tokens": {"input": 800, "output": 600, "total": 1400},
  "cost_usd": "$0.0114",
  "user_message": "Create a quiz about Python",
  "quiz_id": "uuid-or-null",
  "error": null
}
```

### AI Response Format

**Generate Quiz:**
```json
{
  "title": "Python Fundamentals",
  "questions": [
    {
      "text": "What is a list in Python?",
      "explanation": "Lists are ordered, mutable collections",
      "answers": [
        {"text": "An ordered collection", "is_correct": true},
        {"text": "A function", "is_correct": false},
        {"text": "A data type", "is_correct": false},
        {"text": "A module", "is_correct": false}
      ]
    }
  ]
}
```

**Edit Quiz:**
```json
{
  "message": "I've made question 3 more challenging",
  "commands": [
    {
      "action": "update_question",
      "question_id": "uuid",
      "text": "What is the time complexity of list.sort()?",
      "explanation": "Python's sort uses Timsort with O(n log n)"
    }
  ]
}
```

---

## Risk Management

### Risk 1: JSON Fragility

**Risk:** Claude 3.5 Sonnet is excellent, but even the best models sometimes return Markdown backticks (```json) or conversational filler ("Here is the JSON:") before the actual data, breaking the JSON parser.

**Mitigation:**

1. **Robust JSON Cleaner** - In `BedrockProvider`, implement a cleaner that:
   - Strips everything before the first `{` or `[`
   - Strips everything after the last `}` or `]`
   - Removes markdown code fences (```json, ```)
   - Handles edge cases (extra whitespace, newlines)

   ```python
   def clean_json_response(raw_response: str) -> str:
       """Extract clean JSON from Claude's response"""
       # Remove markdown code fences
       cleaned = re.sub(r'```json\s*', '', raw_response)
       cleaned = re.sub(r'```\s*$', '', cleaned)

       # Find first { or [ and last } or ]
       start = min(
           cleaned.find('{') if '{' in cleaned else len(cleaned),
           cleaned.find('[') if '[' in cleaned else len(cleaned)
       )
       end = max(
           cleaned.rfind('}') if '}' in cleaned else -1,
           cleaned.rfind(']') if ']' in cleaned else -1
       )

       if start < len(cleaned) and end >= 0:
           return cleaned[start:end+1]
       return cleaned
   ```

2. **Strict System Prompt** - In `backend/app/ai/prompts.py`, enforce:
   ```
   "You must respond with raw JSON only. No markdown formatting.
    No conversational text. No explanations. Start your response
    with { and end with }."
   ```

3. **Fallback Parsing** - Try multiple parse strategies:
   - First: Parse raw response
   - Second: Clean with regex, then parse
   - Third: Extract JSON with ast.literal_eval
   - Last: Return clear error to user

**Testing:**
- Add unit tests with malformed responses (markdown, extra text)
- Log all parse failures to identify patterns
- Monitor `logs/ai_costs.jsonl` for parse errors

---

### Risk 2: Context Window Explosion

**Risk:** The implementation sends the entire quiz state on every chat message. If a user creates a 50-question quiz, the JSON payload could:
- Exceed input token limits (Claude 3.5 Sonnet has 200K limit, but costs scale)
- Cost $0.10+ per message (at ~30K tokens per large quiz)
- Slow down response times

**Mitigation:**

**For MVP (Phase 4):**
1. **Accept the cost initially** - Monitor real usage patterns before optimizing
2. **Log token usage prominently** - Show users cost impact of large quizzes
3. **Add warning for large quizzes** - If quiz >25 questions, show: "Large quiz detected. Each prompt may cost ~$0.05"

**Post-MVP (Backlog):**
1. **Smart Context Selection** - Send only relevant context based on user intent:
   - "Add a question" → Send quiz metadata only (title, question count)
   - "Make question 3 harder" → Send quiz metadata + question 3 only
   - "Review the entire quiz" → Send full quiz

2. **Context Window Limit** - If quiz >20 questions:
   - Default: Send metadata + last 5 questions
   - User can explicitly request full context: "Review all questions"

3. **Implement Intent Detection** - Simple keyword matching:
   ```python
   def get_required_context(message: str, quiz: Quiz) -> dict:
       if any(word in message.lower() for word in ['add', 'create', 'new']):
           return {'title': quiz.title, 'question_count': len(quiz.questions)}

       # Extract question numbers: "question 3", "Q5", etc.
       question_nums = extract_question_numbers(message)
       if question_nums:
           return {
               'title': quiz.title,
               'questions': [q for q in quiz.questions if q.number in question_nums]
           }

       # Default: full context (with warning)
       return quiz.model_dump()
   ```

**Monitoring:**
- Track average tokens per request in `logs/ai_costs.jsonl`
- Alert if any single request >30K tokens
- Dashboard showing: largest quiz, costliest request, total spend

**Future Optimization Path:**
See `project-management/BACKLOG_TOKEN_OPTIMIZATION.md` for detailed strategies (60-80% token reduction possible).

---

## Success Criteria

**Functionality:**
- ✅ Theme functionality completely removed from codebase
- ✅ User can generate quiz from prompt on home screen
- ✅ User can chat with Sancho to edit quiz via chat panel
- ✅ Sancho's changes apply automatically and show 🤖 in history
- ✅ Rollback works for Sancho's changes (just like manual edits)
- ✅ **User sees prompt count prominently displayed**
- ✅ **No limits enforced on number of prompts**
- ✅ Token usage and costs displayed to user
- ✅ All costs logged to file for monitoring
- ✅ Relative timestamps in quiz list
- ✅ No regressions in Phase 1-3 features
- ✅ Graceful error handling (no auto-retry)

**Testing:**
- ✅ All tests are automated (no manual tests)
- ✅ Default test suite runs with mocked AI (zero cost)
- ✅ Tests verify quiz context is sent to AI
- ✅ Tests verify system prompts are correct
- ✅ Tests verify command validation (error/partial/success)
- ✅ Tests verify JSON parsing robustness
- ✅ 95%+ test coverage maintained
- ✅ Optional real AI tests use Haiku (~$0.001 per run)

---

## Future Optimizations (Backlog)

See `project-management/BACKLOG_TOKEN_OPTIMIZATION.md` for strategies to reduce costs by 60-80%:
- Smart context selection based on intent
- History window reduction (UI: 50, AI: 5 messages)
- Message truncation

These optimizations can be implemented after we validate basic functionality and understand real usage patterns.

---

## UX Mockup

**See:** `project-management/PHASE_4_UX_MOCKUP.html` - Interactive HTML mockup of the quiz editor with chat & navigation

**Three-Panel Layout:**
1. **Chat Panel (Left, 350px):** AI conversation with usage stats footer
2. **Question Navigation (Middle, 240px):** Quick jump to any question with visual indicators
3. **Quiz Editor (Right, Flexible):** Full question editing experience

**Key UX Features:**
- **Chat Panel:** User bubbles (blue, right) vs AI bubbles (gray, left) + usage stats footer
- **Question Nav:** Clickable list with question previews, active state, smooth scrolling
- **Subtle AI Indicators:**
  - Questions modified by AI show small info icon (ℹ️) in both navigation and editor
  - Hover over icon to see "Generated by AI" tooltip
  - No visual noise - clean and minimal
- **Usage Stats:** Footer shows "5 prompts • 3.2K tokens • ~$0.06"
- **Toast Notifications:** Bottom-right for Sancho's actions ("✅ Sancho updated question 3")
- **Inline Editing:** Click any text to edit directly
- **Smooth Navigation:** Click question in nav panel → smooth scroll to question card
- **Highlight Animation:** Yellow pulse (1.5s) when Sancho modifies a question

**Try It:** Open the HTML file in a browser and click different questions in the navigation panel to see smooth scrolling. Hover over the ℹ️ icons to see AI tooltips!

---

## Questions Before Starting

1. Do you have AWS credentials configured? (`AWS_ACCESS_KEY_ID`, etc.)
2. Do you have Claude 3.5 Sonnet access in Bedrock?
3. Does the UX mockup match your vision? Any layout changes needed?
4. Shall we proceed with this plan?
