# Bugs Backlog (M Effort)

**Date:** January 16, 2026
**Status:** 🟡 Fix after urgent bugs
**Filtered:** Medium effort bugs (M)

---

## 🔄 Medium Complexity Bugs

### BUG-B1: Chat and Question panels overlap when both open
**User Experience:** Chat panel and Question navigation panel overlap when both are open, making one unusable

**Effort:** M | **Lines:** ~20-30 lines

**Priority:** 🟠 High
**Location:** `frontend/src/components/QuizEditor.tsx:209-243`, `frontend/src/components/ChatPanel.tsx:117`

**The Problem:**
```tsx
// ChatPanel.tsx
<div className="fixed inset-y-0 left-0 w-96 ...">  // Fixed position, left

// QuizEditor.tsx - both can be open simultaneously
<QuestionNav isOpen={showQuestionNav} />  // In flow, left side
<ChatPanel isOpen={showChat} />           // Fixed, overlaps nav
```

**The Fix (Option 1 - Mutual Exclusion):**
```tsx
// QuizEditor.tsx
const handleToggleChat = () => {
  setShowChat(!showChat)
  if (!showChat) setShowQuestionNav(false)  // Close nav when opening chat
}

const handleToggleNav = () => {
  setShowQuestionNav(!showQuestionNav)
  if (!showQuestionNav) setShowChat(false)  // Close chat when opening nav
}

// Update button handlers:
<button onClick={handleToggleChat}>
  💬 Chat with Sancho
</button>
<button onClick={handleToggleNav}>
  📋 Questions
</button>
```

**The Fix (Option 2 - Dynamic Positioning):**
```tsx
// QuizEditor.tsx - Pass leftOffset to ChatPanel
<ChatPanel
  quizId={quizId}
  isOpen={showChat}
  onClose={() => setShowChat(false)}
  leftOffset={showQuestionNav ? 256 : 0}  // w-64 = 256px
/>

// ChatPanel.tsx - Update interface and styling
interface ChatPanelProps {
  quizId: string
  isOpen: boolean
  onClose: () => void
  leftOffset?: number  // NEW
}

export function ChatPanel({ quizId, isOpen, onClose, leftOffset = 0 }: ChatPanelProps) {
  // ...

  return (
    <div
      className="fixed inset-y-0 w-96 bg-white shadow-xl border-r border-gray-200 flex flex-col z-50"
      style={{ left: `${leftOffset}px` }}
    >
      {/* ... rest of component */}
    </div>
  )
}
```

**Recommendation:** Use Option 1 (mutual exclusion) for simplicity and better UX.

**Impact:** Users cannot use both panels simultaneously, confusing layout

---

### BUG-B2: Cannot cancel quiz generation once started
**User Experience:** Once quiz generation starts, users cannot cancel it even if they made a typo or mistake

**Effort:** M | **Lines:** ~30 lines

**Priority:** 🟠 High
**Location:** `frontend/src/components/GenerationBox.tsx:27-46`

**The Problem:**
```tsx
const handleGenerate = async (promptText: string) => {
  setIsGenerating(true)
  try {
    const response = await apiClient.generateQuiz({ prompt: promptText })
    // ❌ No way to abort this request
  } finally {
    setIsGenerating(false)
  }
}
```

**The Fix:**

Step 1: Add abort controller reference:
```tsx
import { useRef } from 'react'

export function GenerationBox() {
  const [prompt, setPrompt] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const abortControllerRef = useRef<AbortController | null>(null)  // NEW
  // ... other state
```

Step 2: Update handleGenerate:
```tsx
const handleGenerate = async (promptText: string) => {
  if (!promptText.trim() || isGenerating) return

  // Create abort controller for this generation
  abortControllerRef.current = new AbortController()
  setIsGenerating(true)

  try {
    const response = await apiClient.generateQuiz(
      { prompt: promptText },
      { signal: abortControllerRef.current.signal }
    )

    addQuiz(response.quiz)
    incrementPrompts()
    addTokens(response.tokens_used)
    addCost(response.cost_usd)

    navigate(`/quiz/${response.quiz.id}`)
  } catch (error) {
    // Check if error was caused by abort
    if (error.name === 'AbortError') {
      console.log('Generation cancelled by user')
      return  // Don't show error for user-initiated cancellation
    }

    console.error('Failed to generate quiz:', error)
    alert('Failed to generate quiz. Please try again.')
  } finally {
    setIsGenerating(false)
    abortControllerRef.current = null
  }
}
```

Step 3: Add cancel handler:
```tsx
const handleCancel = () => {
  if (abortControllerRef.current) {
    abortControllerRef.current.abort()
    setIsGenerating(false)
  }
}
```

Step 4: Update API client to support abort signal:
```tsx
// frontend/src/api/client.ts
async generateQuiz(
  data: GenerateQuizRequest,
  options?: { signal?: AbortSignal }
): Promise<GenerateQuizResponse> {
  const response = await fetch(`${this.baseUrl}/api/chat/generate`, {
    method: 'POST',
    headers: this.headers,
    body: JSON.stringify(data),
    signal: options?.signal,  // Pass abort signal
  })
  return response.json()
}
```

Step 5: Update UI to show Cancel button:
```tsx
<button
  type="submit"
  disabled={isGenerating || !prompt.trim()}
  className="px-6 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-medium rounded-lg hover:from-indigo-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
>
  {isGenerating ? 'Generating...' : 'Generate'}
</button>

{isGenerating && (
  <button
    type="button"
    onClick={handleCancel}
    className="px-6 py-3 bg-red-600 text-white font-medium rounded-lg hover:bg-red-700 transition-all"
  >
    Cancel
  </button>
)}
```

**Impact:** Users stuck waiting for unwanted quiz, wasted money on mistakes

---

## 📊 Backlog Summary

### Total Backlog Bugs: 2

**By Priority:**
- 🟠 High: 2 bugs

**By Effort:**
- M: 2 bugs (~50-60 lines total)

### Why These Are In Backlog:

1. **More complex to implement** - Require 20-30 lines of changes each
2. **Have workarounds** - Users can still use the app
3. **Fix after urgent bugs** - Urgent bugs break the app or cost money

### When to Fix:

**After all urgent bugs are resolved**, prioritize:
1. **BUG-B1** (panel overlap) - More annoying, affects daily use
2. **BUG-B2** (cancel generation) - Less frequent, but costs money

### Estimated Time:
- **BUG-B1:** 45-60 minutes
- **BUG-B2:** 60-90 minutes
- **Total:** ~2-3 hours

---

## 🎯 Next Steps

1. ✅ Complete all 8 urgent bugs in BUGS_URGENT.md
2. ⏳ Test all urgent fixes
3. ⏳ Fix BUG-B1 (panel overlap)
4. ⏳ Fix BUG-B2 (cancel generation)
5. ⏳ Final testing and verification

---

**Date:** January 16, 2026
**Status:** 🟡 Deferred - Fix after urgent bugs
**Total Backlog Items:** 2 bugs, ~50-60 lines of code
