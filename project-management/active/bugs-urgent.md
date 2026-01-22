# Urgent Bugs (XS & S Effort)

**Date:** January 16, 2026
**Status:** 🔴 Must fix immediately
**Filtered:** Only XS and S effort bugs

---

## 🎯 Quick Wins - Fix These First (XS Effort)

### BUG-1: Browser freezes due to infinite re-render loops (3 components)
**User Experience:** The browser freezes and becomes unresponsive when the app loads due to infinite API request loops

**Effort:** XS | **Lines:** ~9 lines total (3 lines each × 3 bugs)

**Files to Fix:**
1. `frontend/src/components/UsageStats.tsx:7-9`
2. `frontend/src/components/HistoryPanel.tsx:14-18`
3. `frontend/src/components/ChatPanel.tsx:23-27`

**The Problem:**
```tsx
// UsageStats.tsx
useEffect(() => {
  fetchStats()
}, [fetchStats])  // ❌ fetchStats recreated every render → infinite loop

// HistoryPanel.tsx
useEffect(() => {
  if (isOpen) {
    fetchHistory(quizId)
  }
}, [isOpen, quizId, fetchHistory])  // ❌ fetchHistory not stable

// ChatPanel.tsx
useEffect(() => {
  if (isOpen) {
    loadChatHistory()
  }
}, [isOpen, quizId])  // ❌ Missing loadChatHistory causes stale closures
```

**The Fix:**
```tsx
// UsageStats.tsx - Option 1 (simplest)
useEffect(() => {
  fetchStats()
}, [])  // Empty array - run once on mount

// HistoryPanel.tsx
useEffect(() => {
  if (isOpen) {
    fetchHistory(quizId)
  }
}, [isOpen, quizId])  // Remove fetchHistory from deps

// ChatPanel.tsx
useEffect(() => {
  if (isOpen) {
    loadChatHistory()
  }
  // eslint-disable-next-line react-hooks/exhaustive-deps
}, [isOpen, quizId])  // Intentionally omit loadChatHistory
```

---

### BUG-2: Quick Prompt buttons instantly generate without confirmation
**User Experience:** Quick Prompt buttons instantly generate quizzes without confirmation, wasting ~$0.008 per accidental click

**Effort:** XS | **Lines:** ~2 lines

**Location:** `frontend/src/components/GenerationBox.tsx:53-56`

**The Problem:**
```tsx
const handleQuickPrompt = (quickPrompt: string) => {
  setPrompt(quickPrompt)        // Sets input
  handleGenerate(quickPrompt)   // ❌ Immediately generates ($0.008)
}
```

**The Fix:**
```tsx
const handleQuickPrompt = (quickPrompt: string) => {
  setPrompt(quickPrompt)  // Just set input, let user click Generate
  // Remove the handleGenerate call
}
```

---

### BUG-3: Chat shows wrong token counts when switching quizzes
**User Experience:** Chat shows wrong token counts and costs when switching between quizzes

**Effort:** XS | **Lines:** ~5 lines

**Location:** `frontend/src/components/ChatPanel.tsx:17-18, 23-27`

**The Problem:**
```tsx
const [localTokens, setLocalTokens] = useState(0)
const [localCost, setLocalCost] = useState(0)

useEffect(() => {
  if (isOpen) {
    loadChatHistory()  // Loads new quiz's history
  }
  // ❌ Never resets localTokens and localCost
}, [isOpen, quizId])
```

**The Fix:**
```tsx
useEffect(() => {
  // Reset counters when quiz changes
  setLocalTokens(0)
  setLocalCost(0)

  if (isOpen) {
    loadChatHistory()
  }
}, [isOpen, quizId])
```

---

### BUG-4: Edit/Delete buttons don't work on mobile (hover-only)
**User Experience:** On mobile/tablet, Edit and Delete buttons never appear because they require hover

**Effort:** XS (simple fix) | **Lines:** ~5 lines

**Location:** `frontend/src/components/QuizList.tsx:88-105`

**The Problem:**
```tsx
<div className="flex gap-2 mt-4 pt-4 border-t border-slate-100 opacity-0 group-hover:opacity-100 transition-opacity">
  <button>📝 Edit</button>
  <button>🗑️ Delete</button>
</div>
```

**The Fix (Simple):**
```tsx
<div className="flex gap-2 mt-4 pt-4 border-t border-slate-100 opacity-100">
  <button>📝 Edit</button>
  <button>🗑️ Delete</button>
</div>
```

---

## 🔧 Small Fixes - Critical UX Issues (S Effort)

### BUG-5: Navigation "My Quizzes" button does nothing
**User Experience:** The "My Quizzes" navigation button does nothing - it goes to the same page as "Home"

**Effort:** S | **Lines:** ~10 lines

**Location:** `frontend/src/components/Navigation.tsx:36-61`, `frontend/src/App.tsx:30-32`

**The Problem:**
```tsx
// Navigation.tsx
<button onClick={onNavigate}>Home</button>
<button onClick={onNavigate}>My Quizzes</button>  // ❌ Same handler

// App.tsx
const handleNavigate = () => {
  navigate('/')  // Both buttons go to same place
}
```

**The Fix (Simplest - Remove Home button):**
```tsx
// Navigation.tsx - Remove Home button, keep only My Quizzes
<button
  onClick={onNavigate}
  className={`... ${isHome ? 'text-indigo-600 bg-indigo-50' : '...'}`}
>
  My Quizzes
  {isHome && (
    <span className="absolute bottom-0 left-5 right-5 h-[3px] bg-indigo-600 rounded-t-full"></span>
  )}
</button>
```

---

### BUG-6: Chat panel shows empty state then suddenly jumps
**User Experience:** Opening chat panel shows empty state, then suddenly jumps when history loads 1-2 seconds later

**Effort:** S | **Lines:** ~15 lines

**Location:** `frontend/src/components/ChatPanel.tsx:33-40`

**The Problem:**
```tsx
const loadChatHistory = async () => {
  // ❌ No loading state variable
  try {
    const response = await apiClient.getChatHistory(quizId)
    setMessages(response.messages)
  } catch (error) {
    console.error('Failed to load chat history:', error)
  }
}
```

**The Fix:**
```tsx
const [isLoadingHistory, setIsLoadingHistory] = useState(false)

const loadChatHistory = async () => {
  setIsLoadingHistory(true)
  try {
    const response = await apiClient.getChatHistory(quizId)
    setMessages(response.messages)
  } catch (error) {
    console.error('Failed to load chat history:', error)
  } finally {
    setIsLoadingHistory(false)
  }
}

// In render (around line 136):
{isLoadingHistory ? (
  <div className="text-center text-gray-500 py-8">
    Loading chat history...
  </div>
) : messages.length === 0 ? (
  <div className="text-center text-gray-500 py-8">
    <p>Ask Sancho to modify your quiz!</p>
    <p className="text-sm mt-2">Try: "Add 3 questions about Python loops"</p>
  </div>
) : (
  // Render messages
  messages.map((message) => (
    // ... existing message rendering
  ))
)}
```

---

### BUG-7: Error messages look like normal AI responses
**User Experience:** Error messages look identical to normal AI responses - users can't tell when something went wrong

**Effort:** S | **Lines:** ~20 lines

**Location:** `frontend/src/components/ChatPanel.tsx:97-108`

**The Problem:**
```tsx
catch (error) {
  setMessages((prev) => [
    ...prev,
    {
      id: crypto.randomUUID(),
      role: 'assistant',  // ❌ Same role as normal message
      content: 'Sorry, I encountered an error. Please try again.',
      timestamp: new Date().toISOString(),
    },
  ])
}
```

**The Fix:**

Step 1: Update ChatMessage type in `frontend/src/api/types.ts`:
```tsx
export interface ChatMessage {
  id: string
  quiz_id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  tokens_used?: number
  isError?: boolean  // NEW
}
```

Step 2: Update error handling in ChatPanel.tsx:
```tsx
catch (error) {
  console.error('Failed to send message:', error)
  setMessages((prev) => [
    ...prev,
    {
      id: crypto.randomUUID(),
      quiz_id: quizId,
      role: 'assistant',
      content: 'Sorry, I encountered an error. Please try again.',
      timestamp: new Date().toISOString(),
      isError: true,  // Mark as error
    },
  ])
}
```

Step 3: Update rendering (around line 148):
```tsx
<div
  className={`max-w-[80%] rounded-lg px-4 py-2 ${
    message.role === 'user'
      ? 'bg-indigo-600 text-white'
      : message.isError
      ? 'bg-red-100 text-red-800 border border-red-300'
      : 'bg-gray-100 text-gray-900'
  }`}
>
  {message.isError && <span className="mr-2">⚠️</span>}
  <p className="text-sm whitespace-pre-wrap">{message.content}</p>
</div>
```

---

### BUG-8: Partial AI command failures are silent
**User Experience:** When AI commands partially fail, users see "success" message but some changes weren't applied

**Effort:** S | **Lines:** ~10 lines

**Location:** `frontend/src/components/ChatPanel.tsx:90-96`

**The Problem:**
```tsx
if (response.status === 'success') {
  console.log('✅', response.message)
} else if (response.status === 'partial') {
  console.warn('⚠️', response.message, '(Some commands failed)', response.errors)
  // ❌ Only logs to console, user never sees failures
}
```

**The Fix:**
```tsx
// Build message content that includes errors for user
let messageContent = response.message

if (response.status === 'partial' && response.errors.length > 0) {
  messageContent += '\n\n⚠️ Some commands failed:\n' +
    response.errors.map(e => `❌ ${e}`).join('\n')
}

setMessages((prev) => [
  ...prev,
  {
    id: crypto.randomUUID(),
    quiz_id: quizId,
    role: 'assistant',
    content: messageContent,  // Include errors in message
    timestamp: new Date().toISOString(),
    tokens_used: response.tokens_used,
    isError: response.status === 'error',
  },
])
```

---

## 📊 Summary

### Total Urgent Bugs: 8

**By Effort:**
- **XS (4 bugs):** ~21 lines total
- **S (4 bugs):** ~55 lines total

**Total Lines to Change:** ~76 lines

### Fix Order (Recommended):

1. **BUG-1** (XS, ~9 lines) - Fix infinite loops → **app is unusable without this**
2. **BUG-2** (XS, ~2 lines) - Stop auto-generation → **costs money**
3. **BUG-3** (XS, ~5 lines) - Reset chat state → **wrong information**
4. **BUG-4** (XS, ~5 lines) - Fix mobile buttons → **mobile broken**
5. **BUG-5** (S, ~10 lines) - Fix navigation → **confusing UX**
6. **BUG-8** (S, ~10 lines) - Show partial failures → **silent errors**
7. **BUG-6** (S, ~15 lines) - Add loading state → **jarring UX**
8. **BUG-7** (S, ~20 lines) - Style error messages → **error visibility**

### Estimated Time:
- **XS bugs (1-4):** 30-45 minutes total
- **S bugs (5-8):** 1-2 hours total
- **Total time:** ~2-3 hours for all urgent bugs

---

**Date:** January 16, 2026
**Priority:** 🔴 Critical - Fix before any other work
**Impact:** App freezes, costs money, confusing UX, broken mobile
