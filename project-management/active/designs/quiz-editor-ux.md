# Quiz Editor UX Redesign Plan

## ⚠️ CRITICAL TECHNICAL CONSTRAINT: Tailwind Dynamic Classes

**IMPORTANT:** Tailwind's JIT compiler cannot process dynamically constructed class strings. This will NOT work:

```tsx
// ❌ WRONG - Tailwind cannot extract classes from template literals
<div className={`lg:ml-[${totalOffset}px] ml-0`}>
```

**Solution:** Use inline `style` attribute for dynamic pixel values:

```tsx
// ✅ CORRECT - Use inline styles for dynamic values
<div
  className="transition-[margin-left] duration-300 ease-in-out"
  style={{ marginLeft: isDesktop ? `${totalOffset}px` : '0px' }}
>
```

This applies to all dynamic spacing calculations in this plan. Always use:
- **Tailwind classes** for static values and transitions
- **Inline styles** for dynamic pixel calculations

---

## Overview
Redesign the quiz editor page to improve usability with a three-column layout: AI Chat (always open, left), Question Navigation (always visible, center-left with independent scroll), and Main Content (center-right).

## Current State Analysis

### Current Layout
- **ChatPanel**: Fixed overlay (left: 0, width: 384px), toggleable via button
- **QuestionNav**: Relative positioned sidebar (width: 256px), toggleable via button
- **Main Content**: Flex-1, normal document flow scrolling
- **Controls**: 6 buttons in header (Chat, Questions, History, Export, Delete)

### Current Issues
1. Chat requires toggle to open - not always visible
2. Question nav is part of normal flow - scrolls with page
3. Too many buttons in header create visual clutter
4. Independent scrolling not implemented for question nav

## Proposed Solution

### New Layout Architecture

**Expanded State (Desktop):**
```
┌─────────────┬──────────────┬────────────────────────────┐
│  AI Chat    │  Question    │   Main Content             │
│  (fixed)    │  Navigation  │   (flex with margin)       │
│  [collapse] │  [collapse]  │                            │
│  w-96       │  w-64        │   ml-[640px] (96+64+gap)   │
│  left-0     │  left-96     │                            │
│  full-h     │  full-h      │   Scrollable questions     │
│  scroll-y   │  scroll-y    │                            │
│  z-50       │  z-40        │                            │
└─────────────┴──────────────┴────────────────────────────┘
```

**Collapsed State (Desktop - Jira-style):**
```
┌──┬──┬──────────────────────────────────────────────────┐
│💬│📋│   Main Content (more space)                     │
││ ││ │                                                  │
│w │w │   ml-[96px] (48+48)                             │
│12│12│                                                  │
│  │  │   Questions                                      │
│  │  │                                                  │
└──┴──┴──────────────────────────────────────────────────┘
```

**Mobile (<1024px):**
```
┌────────────────────────────────────────────────────────┐
│   Main Content (full width)                           │
│                                                        │
│   Questions                                            │
│                                                        │
│                                         [💬] [📋]      │
│                                      (float buttons)   │
└────────────────────────────────────────────────────────┘
```

### Design Decisions

**Three-Panel Layout:**
- Left: ChatPanel (384px) - Always visible, fixed position
- Center-left: QuestionNav (256px) - Always visible, fixed position with independent scroll
- Right: Main content area - Offset by 640px (384+256) to account for fixed panels

**Visual Hierarchy:**
- Chat: z-50 (highest) - primary interaction
- Question Nav: z-40 - secondary navigation
- Main content: Normal flow - tertiary content area

**Menu Consolidation:**
- Primary: "Quick Menu" dropdown (⋮ icon) with History, Export, Delete
- Removed: Individual buttons for Chat/Questions toggles

**Smooth Animations:**
- Panel collapse/expand: 0.3s ease-in-out transition on width and position
- Main content margin: 0.3s smooth shift as panels collapse/expand
- All animations use CSS transitions for optimal performance
- No opacity fading - just smooth movement transitions

## Implementation Steps

### 1. Update ChatPanel Component
**File:** `frontend/src/components/ChatPanel.tsx`

**Changes:**
- Add collapse functionality with icon-only collapsed state
- Update interface to support collapsed/expanded states
- Add collapse/expand button in header
- Support mobile overlay mode

**Implementation:**
```tsx
interface ChatPanelProps {
  quizId: string
  collapsed?: boolean
  onCollapse?: () => void
  onExpand?: () => void
  isMobileOverlay?: boolean
  onClose?: () => void
}

export function ChatPanel({ quizId, collapsed, onCollapse, onExpand, isMobileOverlay, onClose }: ChatPanelProps) {
  // ... existing state ...

  // Expanded view (full chat UI)
  if (!collapsed) {
    return (
      <div className="fixed left-0 top-16 bottom-0 w-96 bg-white shadow-xl border-r border-gray-200 flex flex-col z-50">
        <div className="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
          <h3 className="font-semibold text-gray-900">Chat with Sancho</h3>
          <div className="flex gap-2">
            {onCollapse && (
              <button onClick={onCollapse} className="text-gray-500 hover:text-gray-700" title="Collapse">
                ‹
              </button>
            )}
            {isMobileOverlay && onClose && (
              <button onClick={onClose} className="text-gray-500 hover:text-gray-700">×</button>
            )}
          </div>
        </div>
        {/* ... rest of existing chat UI ... */}
      </div>
    )
  }

  // Collapsed view (icon bar only)
  return (
    <div className="fixed left-0 top-16 bottom-0 w-12 bg-gray-800 flex flex-col items-center gap-4 py-4 z-50">
      <button
        onClick={onExpand}
        className="text-white text-2xl hover:scale-110 transition-transform"
        title="Open Chat"
      >
        💬
      </button>
    </div>
  )
}
```

**Key attributes:**
- Expanded: `w-96` (384px), full chat UI
- Collapsed: `w-12` (48px), dark icon bar
- `top-16` - Below navigation (64px)
- `z-50` - Highest layer
- Smooth transitions: `transition-all duration-300 ease-in-out` on width and position only

### 2. Update QuestionNav Component
**File:** `frontend/src/components/QuestionNav.tsx`

**Changes:**
- Add collapse functionality with icon-only collapsed state
- Dynamic left positioning based on chat panel state
- Add collapse/expand button in header
- Support mobile overlay mode

**Implementation:**
```tsx
interface QuestionNavProps {
  questions: Question[]
  activeQuestionId: string | null
  onQuestionClick: (questionId: string) => void
  collapsed?: boolean
  onCollapse?: () => void
  onExpand?: () => void
  chatCollapsed?: boolean
  isMobileOverlay?: boolean
  onClose?: () => void
}

export function QuestionNav({
  questions,
  activeQuestionId,
  onQuestionClick,
  collapsed,
  onCollapse,
  onExpand,
  chatCollapsed,
  isMobileOverlay,
  onClose
}: QuestionNavProps) {
  // Calculate left position based on chat state
  const leftPosition = chatCollapsed ? 'left-12' : 'left-96'

  // Expanded view (full question list)
  if (!collapsed) {
    return (
      <div className={`fixed ${leftPosition} top-16 bottom-0 w-64 bg-gray-50 border-r border-gray-200 overflow-y-auto z-40`}>
        <div className="p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900">
              Questions ({questions.length})
            </h3>
            <div className="flex gap-2">
              {onCollapse && (
                <button onClick={onCollapse} className="text-gray-500 hover:text-gray-700" title="Collapse">
                  ‹
                </button>
              )}
              {isMobileOverlay && onClose && (
                <button onClick={onClose} className="text-gray-500 hover:text-gray-700">×</button>
              )}
            </div>
          </div>
          {/* ... existing question list ... */}
        </div>
      </div>
    )
  }

  // Collapsed view (icon bar only)
  return (
    <div className={`fixed ${leftPosition} top-16 bottom-0 w-12 bg-gray-800 flex flex-col items-center gap-4 py-4 z-40`}>
      <button
        onClick={onExpand}
        className="text-white text-2xl hover:scale-110 transition-transform"
        title="Questions"
      >
        📋
      </button>
      <div className="text-white text-xs">{questions.length}</div>
    </div>
  )
}
```

**Key attributes:**
- Expanded: `w-64` (256px), full question list
- Collapsed: `w-12` (48px), dark icon bar with count
- Dynamic `left`: `left-96` or `left-12` based on chat state
- `overflow-y-auto` - Independent scrolling
- `z-40` - Below chat
- Smooth transitions: `transition-all duration-300 ease-in-out` on width and position only

### 3. Update QuizEditor Layout
**File:** `frontend/src/components/QuizEditor.tsx`

**Major Changes:**

**3a. Update State Management:**
```tsx
// REPLACE toggle states with collapse states:
// REMOVE:
const [showChat, setShowChat] = useState(false)
const [showQuestionNav, setShowQuestionNav] = useState(true)

// ADD:
const [chatCollapsed, setChatCollapsed] = useState(false)
const [navCollapsed, setNavCollapsed] = useState(false)
const [mobileChatOpen, setMobileChatOpen] = useState(false)
const [mobileNavOpen, setMobileNavOpen] = useState(false)
```

**3b. Update Main Content Container:**
```tsx
// Current:
<div className="flex gap-4">
  <QuestionNav ... isOpen={showQuestionNav} />
  <div className="flex-1 space-y-6">

// NEW - Dynamic margin based on collapsed state:
// IMPORTANT: Cannot use template literals with Tailwind classes!
// Tailwind JIT compiler needs complete class strings at build time.
// Use inline styles for dynamic values instead.

const chatWidth = chatCollapsed ? 48 : 384
const navWidth = navCollapsed ? 48 : 256
const totalOffset = chatWidth + navWidth

<div
  className="ml-0 space-y-6 lg:transition-[margin-left] lg:duration-300 lg:ease-in-out"
  style={{
    marginLeft: window.innerWidth >= 1024 ? `${totalOffset}px` : '0px'
  }}
>
  {/* Questions content */}
</div>

// OR even simpler - let CSS handle the desktop check:
<div
  className="space-y-6 transition-[margin-left] duration-300 ease-in-out"
  style={{ marginLeft: `${totalOffset}px` }}
>
  {/* Mobile hiding is handled by lg:hidden on the sidebars */}
</div>

// Chat and QuestionNav rendered separately outside this container
// Chat: left-0, collapsible
// QuestionNav: left-[384px] or left-[48px] based on chat state
```

**3c. Create QuickMenu Component:**
Create new dropdown menu component for secondary actions

```tsx
// New component in same file or separate
function QuickMenu({ onHistory, onExport, onDelete }) {
  const [isOpen, setIsOpen] = useState(false)

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="px-4 py-2.5 text-sm font-medium text-slate-600 bg-slate-50 border border-slate-200 rounded-lg hover:bg-slate-100"
      >
        ⋮ Menu
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-slate-200 py-1 z-50">
          <button onClick={onHistory} className="w-full text-left px-4 py-2 hover:bg-slate-50">
            ⏱️ History
          </button>
          <button onClick={onExport} className="w-full text-left px-4 py-2 hover:bg-slate-50">
            ⤓ Export
          </button>
          <button onClick={onDelete} className="w-full text-left px-4 py-2 hover:bg-red-50 text-red-700">
            🗑️ Delete Quiz
          </button>
        </div>
      )}
    </div>
  )
}
```

**3d. Update Button Section:**
```tsx
// Current (6 buttons):
<div className="flex gap-3 flex-wrap">
  <button>💬 Chat</button>
  <button>📋 Questions</button>
  <button>⏱️ History</button>
  <button>⤓ Export</button>
  <button>🗑️ Delete</button>
</div>

// NEW (1 menu):
<div className="flex gap-3 flex-wrap">
  <QuickMenu
    onHistory={() => setShowHistory(true)}
    onExport={handleExport}
    onDelete={handleDeleteQuiz}
  />
</div>
```

**3e. Update Component Rendering:**
```tsx
// Calculate dynamic margins
const chatWidth = chatCollapsed ? 48 : 384
const navWidth = navCollapsed ? 48 : 256
const totalOffset = chatWidth + navWidth

// For responsive margin handling, use a hook or direct inline style
// Option 1: Use window size tracking
const [isDesktop, setIsDesktop] = useState(window.innerWidth >= 1024)

useEffect(() => {
  const handleResize = () => setIsDesktop(window.innerWidth >= 1024)
  window.addEventListener('resize', handleResize)
  return () => window.removeEventListener('resize', handleResize)
}, [])

return (
  <>
    {/* Desktop: Always-visible Chat Panel with collapse */}
    <div className="hidden lg:block">
      <ChatPanel
        quizId={quizId}
        collapsed={chatCollapsed}
        onCollapse={() => setChatCollapsed(true)}
        onExpand={() => setChatCollapsed(false)}
      />
    </div>

    {/* Desktop: Always-visible Question Navigation with collapse */}
    <div className="hidden lg:block">
      <QuestionNav
        questions={currentQuiz.questions}
        activeQuestionId={activeQuestionId}
        onQuestionClick={handleQuestionClick}
        collapsed={navCollapsed}
        onCollapse={() => setNavCollapsed(true)}
        onExpand={() => setNavCollapsed(false)}
        chatCollapsed={chatCollapsed}
      />
    </div>

    {/* Mobile: Floating toggle buttons */}
    <div className="lg:hidden fixed bottom-4 right-4 flex flex-col gap-2 z-50">
      <button
        onClick={() => setMobileChatOpen(true)}
        className="w-12 h-12 rounded-full bg-indigo-600 text-white shadow-lg flex items-center justify-center"
      >
        💬
      </button>
      <button
        onClick={() => setMobileNavOpen(true)}
        className="w-12 h-12 rounded-full bg-purple-600 text-white shadow-lg flex items-center justify-center"
      >
        📋
      </button>
    </div>

    {/* Mobile: Chat overlay */}
    {mobileChatOpen && (
      <div className="lg:hidden fixed inset-0 bg-black/50 z-50" onClick={() => setMobileChatOpen(false)}>
        <div onClick={(e) => e.stopPropagation()}>
          <ChatPanel
            quizId={quizId}
            isMobileOverlay
            onClose={() => setMobileChatOpen(false)}
          />
        </div>
      </div>
    )}

    {/* Mobile: Nav overlay */}
    {mobileNavOpen && (
      <div className="lg:hidden fixed inset-0 bg-black/50 z-50" onClick={() => setMobileNavOpen(false)}>
        <div onClick={(e) => e.stopPropagation()}>
          <QuestionNav
            questions={currentQuiz.questions}
            activeQuestionId={activeQuestionId}
            onQuestionClick={(id) => {
              handleQuestionClick(id)
              setMobileNavOpen(false)
            }}
            isMobileOverlay
            onClose={() => setMobileNavOpen(false)}
          />
        </div>
      </div>
    )}

    {/* Main content with dynamic margin - CRITICAL: Use inline style, not template literal classes! */}
    <div
      className="px-8 py-10 transition-[margin-left] duration-300 ease-in-out"
      style={{
        marginLeft: isDesktop ? `${totalOffset}px` : '0px'
      }}
    >
      {/* Breadcrumb, header, questions */}
    </div>

    {/* History modal (unchanged) */}
    <HistoryPanel ... />
  </>
)
```

### 4. Update Type Definitions

**ChatPanel interface:**
```tsx
interface ChatPanelProps {
  quizId: string
  collapsed?: boolean          // Desktop collapse state
  onCollapse?: () => void      // Desktop collapse handler
  onExpand?: () => void        // Desktop expand handler
  isMobileOverlay?: boolean    // Mobile overlay mode
  onClose?: () => void         // Mobile close handler
}
```

**QuestionNav interface:**
```tsx
interface QuestionNavProps {
  questions: Question[]
  activeQuestionId: string | null
  onQuestionClick: (questionId: string) => void
  collapsed?: boolean          // Desktop collapse state
  onCollapse?: () => void      // Desktop collapse handler
  onExpand?: () => void        // Desktop expand handler
  chatCollapsed?: boolean      // To calculate left position
  isMobileOverlay?: boolean    // Mobile overlay mode
  onClose?: () => void         // Mobile close handler
}
```

### 5. Collapsible Sidebar Feature (Jira-style)

**Desktop Collapse Behavior:**
Each sidebar (Chat & Question Nav) can collapse to a minimal icon bar:
- **Expanded state**: Full width (384px for chat, 256px for nav)
- **Collapsed state**: Minimal width (48px icon bar)
- **Toggle**: Collapse button in sidebar header

**Animation Implementation:**
Simple state toggles with CSS transitions - no complex JavaScript animations needed.

1. **On Collapse Click:**
   - Set collapsed state to true
   - CSS transitions handle smooth width/position changes (0.3s)
   - Main content margin adjusts smoothly (0.3s)

2. **On Expand Click:**
   - Set collapsed state to false
   - CSS transitions handle smooth width/position changes (0.3s)
   - Main content margin adjusts smoothly (0.3s)

**Implementation:**
```tsx
// Add state for collapse
const [chatCollapsed, setChatCollapsed] = useState(false)
const [navCollapsed, setNavCollapsed] = useState(false)

// ChatPanel widths with transitions
const chatWidth = chatCollapsed ? 'w-12' : 'w-96'
const navWidth = navCollapsed ? 'w-12' : 'w-64'
// IMPORTANT: Use inline styles for dynamic pixel values, not Tailwind template literals
const totalOffset = (chatCollapsed ? 48 : 384) + (navCollapsed ? 48 : 256)

// Simple collapse handlers - CSS handles the smooth transitions
const handleChatCollapse = () => setChatCollapsed(true)
const handleChatExpand = () => setChatCollapsed(false)

// Collapsed view shows only icons vertically
{chatCollapsed ? (
  <div className="fixed left-0 top-16 bottom-0 w-12 bg-gray-800 flex flex-col items-center gap-4 py-4 z-50 transition-all duration-300">
    <button onClick={handleChatExpand}>💬</button>
  </div>
) : (
  <ChatPanel onCollapse={handleChatCollapse} className="transition-all duration-300" />
)}
```

**Collapsed State:**
- Background: Dark gray (`bg-gray-800`)
- Width: 48px (`w-12`)
- Icons: Vertical stack with labels on hover
- Expand on click
- Smooth movement transitions only (no fade)

### 6. Responsive Mobile Behavior

**Tablet/Mobile (< 1024px):**
- Panels become overlays (not fixed in layout)
- Main content takes full width
- Floating action buttons to toggle panels

```tsx
// Responsive main content
<div className="lg:ml-[640px] ml-0 px-8 py-10">

// Mobile toggle buttons
<div className="lg:hidden fixed bottom-4 right-4 flex gap-2 z-50">
  <button onClick={() => setMobileChatOpen(!mobileChatOpen)}
          className="w-12 h-12 rounded-full bg-indigo-600 text-white shadow-lg">
    💬
  </button>
  <button onClick={() => setMobileNavOpen(!mobileNavOpen)}
          className="w-12 h-12 rounded-full bg-purple-600 text-white shadow-lg">
    📋
  </button>
</div>

// Mobile overlays
{mobileChatOpen && (
  <div className="lg:hidden fixed inset-0 bg-black/50 z-40" onClick={() => setMobileChatOpen(false)}>
    <ChatPanel onClose={() => setMobileChatOpen(false)} />
  </div>
)}
```

## CSS/Styling Requirements for Smooth Animations

Simple CSS transitions for smooth movement - no complex animations needed.

**Use Tailwind utilities:**
- Panels: `transition-all duration-300 ease-in-out`
- Main content: `transition-[margin-left] duration-300 ease-in-out`

**Or custom CSS:**
```css
/* Panel transitions - width and position only */
.panel-transition {
  transition: width 0.3s ease-in-out,
              left 0.3s ease-in-out;
}

/* Main content margin transition */
.main-content-transition {
  transition: margin-left 0.3s ease-in-out;
}
```

**That's it!** No fade animations, no complex timing sequences - just smooth movement.

## Files to Modify

1. **frontend/src/components/QuizEditor.tsx** (Primary changes)
   - Remove chat/questions state management
   - Update layout structure with margins
   - Create QuickMenu component
   - Simplify button section
   - Update rendering logic

2. **frontend/src/components/ChatPanel.tsx** (Medium changes)
   - Remove conditional render
   - Update interface (remove isOpen, onClose)
   - Adjust positioning for fixed layout
   - Remove close button from header

3. **frontend/src/components/QuestionNav.tsx** (Medium changes)
   - Remove conditional render
   - Update to fixed positioning
   - Update interface (remove isOpen)
   - Ensure independent scrolling

## UX Improvements Summary

### Before → After

**Visibility:**
- Chat: Toggle required → Always visible
- Question Nav: Toggle required → Always visible

**Scrolling:**
- Question Nav: Scrolls with page → Independent scroll container
- Chat: Already independent → Remains independent
- Main Content: Normal scroll → Normal scroll (unchanged)

**Controls:**
- 5-6 buttons → 1 clean menu dropdown
- Less visual clutter → Cleaner header
- Toggle overhead → Direct access

**Layout:**
- Flex-based flow → Fixed three-column
- Chat overlays → Dedicated space
- Nav in flow → Fixed positioning

**Usability Gains:**
1. **No context switching** - Chat always available for questions
2. **Quick navigation** - Question list always visible for jumping
3. **Independent scrolling** - Navigate questions without losing place in main content
4. **Cleaner interface** - Consolidated actions in menu
5. **More content visibility** - Fixed panels = consistent available space

## Automated Test Plan

### Test Framework Setup
- **Framework:** Jest + React Testing Library
- **Location:** `frontend/src/components/__tests__/`
- **Run command:** `npm test` or `npm run test:watch`

### Test Files to Create

#### 1. `QuizEditor.test.tsx` - Main Layout Tests

```typescript
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { QuizEditor } from '../QuizEditor'
import { BrowserRouter } from 'react-router-dom'

// Mock dependencies
jest.mock('../ChatPanel', () => ({
  ChatPanel: ({ collapsed, onCollapse, onExpand }: any) => (
    <div data-testid="chat-panel" data-collapsed={collapsed}>
      {!collapsed && <button onClick={onCollapse}>Collapse Chat</button>}
      {collapsed && <button onClick={onExpand}>Expand Chat</button>}
    </div>
  )
}))

jest.mock('../QuestionNav', () => ({
  QuestionNav: ({ collapsed, onCollapse, onExpand, chatCollapsed }: any) => (
    <div data-testid="question-nav" data-collapsed={collapsed} data-chat-collapsed={chatCollapsed}>
      {!collapsed && <button onClick={onCollapse}>Collapse Nav</button>}
      {collapsed && <button onClick={onExpand}>Expand Nav</button>}
    </div>
  )
}))

describe('QuizEditor - Three Column Layout', () => {

  test('renders with both panels expanded by default', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    const chatPanel = screen.getByTestId('chat-panel')
    const questionNav = screen.getByTestId('question-nav')

    expect(chatPanel).toHaveAttribute('data-collapsed', 'false')
    expect(questionNav).toHaveAttribute('data-collapsed', 'false')
  })

  test('chat panel collapses when collapse button clicked', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    const collapseBtn = screen.getByText('Collapse Chat')
    fireEvent.click(collapseBtn)

    const chatPanel = screen.getByTestId('chat-panel')
    expect(chatPanel).toHaveAttribute('data-collapsed', 'true')
  })

  test('chat panel expands when expand button clicked', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    // Collapse first
    fireEvent.click(screen.getByText('Collapse Chat'))

    // Then expand
    const expandBtn = screen.getByText('Expand Chat')
    fireEvent.click(expandBtn)

    const chatPanel = screen.getByTestId('chat-panel')
    expect(chatPanel).toHaveAttribute('data-collapsed', 'false')
  })

  test('question nav collapses when collapse button clicked', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    const collapseBtn = screen.getByText('Collapse Nav')
    fireEvent.click(collapseBtn)

    const questionNav = screen.getByTestId('question-nav')
    expect(questionNav).toHaveAttribute('data-collapsed', 'true')
  })

  test('question nav expands when expand button clicked', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    // Collapse first
    fireEvent.click(screen.getByText('Collapse Nav'))

    // Then expand
    const expandBtn = screen.getByText('Expand Nav')
    fireEvent.click(expandBtn)

    const questionNav = screen.getByTestId('question-nav')
    expect(questionNav).toHaveAttribute('data-collapsed', 'false')
  })

  test('main content has correct margin when both panels expanded', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    const mainContent = screen.getByTestId('main-content')
    // 384px (chat) + 256px (nav) = 640px
    expect(mainContent).toHaveStyle({ marginLeft: '640px' })
  })

  test('main content margin adjusts when chat collapses', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Chat'))

    const mainContent = screen.getByTestId('main-content')
    // 48px (chat collapsed) + 256px (nav) = 304px
    expect(mainContent).toHaveStyle({ marginLeft: '304px' })
  })

  test('main content margin adjusts when nav collapses', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Nav'))

    const mainContent = screen.getByTestId('main-content')
    // 384px (chat) + 48px (nav collapsed) = 432px
    expect(mainContent).toHaveStyle({ marginLeft: '432px' })
  })

  test('main content margin adjusts when both panels collapse', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Chat'))
    fireEvent.click(screen.getByText('Collapse Nav'))

    const mainContent = screen.getByTestId('main-content')
    // 48px (chat collapsed) + 48px (nav collapsed) = 96px
    expect(mainContent).toHaveStyle({ marginLeft: '96px' })
  })

  test('question nav receives chatCollapsed prop when chat collapses', () => {
    render(<BrowserRouter><QuizEditor /></BrowserRouter>)

    fireEvent.click(screen.getByText('Collapse Chat'))

    const questionNav = screen.getByTestId('question-nav')
    expect(questionNav).toHaveAttribute('data-chat-collapsed', 'true')
  })
})
```

#### 2. `QuickMenu.test.tsx` - Menu Dropdown Tests

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { QuickMenu } from '../QuickMenu'

describe('QuickMenu Component', () => {

  const mockHandlers = {
    onHistory: jest.fn(),
    onExport: jest.fn(),
    onDelete: jest.fn()
  }

  beforeEach(() => {
    jest.clearAllMocks()
  })

  test('menu is hidden by default', () => {
    render(<QuickMenu {...mockHandlers} />)

    expect(screen.queryByText('History')).not.toBeInTheDocument()
    expect(screen.queryByText('Export')).not.toBeInTheDocument()
    expect(screen.queryByText('Delete Quiz')).not.toBeInTheDocument()
  })

  test('menu opens when button clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    const menuButton = screen.getByText(/Menu/i)
    fireEvent.click(menuButton)

    expect(screen.getByText(/History/i)).toBeInTheDocument()
    expect(screen.getByText(/Export/i)).toBeInTheDocument()
    expect(screen.getByText(/Delete Quiz/i)).toBeInTheDocument()
  })

  test('menu closes when clicking outside', () => {
    render(<QuickMenu {...mockHandlers} />)

    // Open menu
    fireEvent.click(screen.getByText(/Menu/i))
    expect(screen.getByText(/History/i)).toBeInTheDocument()

    // Click outside (document body)
    fireEvent.click(document.body)
    expect(screen.queryByText(/History/i)).not.toBeInTheDocument()
  })

  test('calls onHistory when History clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    fireEvent.click(screen.getByText(/Menu/i))
    fireEvent.click(screen.getByText(/History/i))

    expect(mockHandlers.onHistory).toHaveBeenCalledTimes(1)
  })

  test('calls onExport when Export clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    fireEvent.click(screen.getByText(/Menu/i))
    fireEvent.click(screen.getByText(/Export/i))

    expect(mockHandlers.onExport).toHaveBeenCalledTimes(1)
  })

  test('calls onDelete when Delete clicked', () => {
    render(<QuickMenu {...mockHandlers} />)

    fireEvent.click(screen.getByText(/Menu/i))
    fireEvent.click(screen.getByText(/Delete Quiz/i))

    expect(mockHandlers.onDelete).toHaveBeenCalledTimes(1)
  })
})
```

#### 3. `ChatPanel.test.tsx` - Chat Panel Tests

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { ChatPanel } from '../ChatPanel'

describe('ChatPanel Component', () => {

  const defaultProps = {
    quizId: 'test-quiz-123'
  }

  test('renders expanded by default', () => {
    render(<ChatPanel {...defaultProps} />)

    expect(screen.getByText(/Chat with Sancho/i)).toBeInTheDocument()
    expect(screen.getByPlaceholderText(/Ask Sancho/i)).toBeInTheDocument()
  })

  test('renders collapsed icon bar when collapsed prop is true', () => {
    render(<ChatPanel {...defaultProps} collapsed={true} />)

    expect(screen.queryByText(/Chat with Sancho/i)).not.toBeInTheDocument()
    expect(screen.getByTitle(/Open Chat/i)).toBeInTheDocument()
  })

  test('calls onCollapse when collapse button clicked', () => {
    const onCollapse = jest.fn()
    render(<ChatPanel {...defaultProps} onCollapse={onCollapse} />)

    const collapseBtn = screen.getByTitle(/Collapse/i)
    fireEvent.click(collapseBtn)

    expect(onCollapse).toHaveBeenCalledTimes(1)
  })

  test('calls onExpand when expand button clicked in collapsed state', () => {
    const onExpand = jest.fn()
    render(<ChatPanel {...defaultProps} collapsed={true} onExpand={onExpand} />)

    const expandBtn = screen.getByTitle(/Open Chat/i)
    fireEvent.click(expandBtn)

    expect(onExpand).toHaveBeenCalledTimes(1)
  })

  test('shows close button in mobile overlay mode', () => {
    const onClose = jest.fn()
    render(<ChatPanel {...defaultProps} isMobileOverlay={true} onClose={onClose} />)

    const closeBtn = screen.getByText('×')
    expect(closeBtn).toBeInTheDocument()

    fireEvent.click(closeBtn)
    expect(onClose).toHaveBeenCalledTimes(1)
  })

  test('does not show close button in desktop mode', () => {
    render(<ChatPanel {...defaultProps} />)

    expect(screen.queryByText('×')).not.toBeInTheDocument()
  })
})
```

#### 4. `QuestionNav.test.tsx` - Question Navigation Tests

```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { QuestionNav } from '../QuestionNav'

describe('QuestionNav Component', () => {

  const mockQuestions = [
    { id: 'q1', question: 'What is React?', order: 1 },
    { id: 'q2', question: 'What is TypeScript?', order: 2 },
    { id: 'q3', question: 'What is Jest?', order: 3 }
  ]

  const defaultProps = {
    questions: mockQuestions,
    activeQuestionId: 'q1',
    onQuestionClick: jest.fn()
  }

  beforeEach(() => {
    jest.clearAllMocks()
  })

  test('renders all questions', () => {
    render(<QuestionNav {...defaultProps} />)

    expect(screen.getByText(/What is React?/i)).toBeInTheDocument()
    expect(screen.getByText(/What is TypeScript?/i)).toBeInTheDocument()
    expect(screen.getByText(/What is Jest?/i)).toBeInTheDocument()
  })

  test('displays correct question count', () => {
    render(<QuestionNav {...defaultProps} />)

    expect(screen.getByText(/Questions \(3\)/i)).toBeInTheDocument()
  })

  test('renders collapsed icon bar when collapsed prop is true', () => {
    render(<QuestionNav {...defaultProps} collapsed={true} />)

    expect(screen.queryByText(/What is React?/i)).not.toBeInTheDocument()
    expect(screen.getByTitle(/Questions/i)).toBeInTheDocument()
  })

  test('shows question count in collapsed state', () => {
    render(<QuestionNav {...defaultProps} collapsed={true} />)

    expect(screen.getByText('3')).toBeInTheDocument()
  })

  test('calls onQuestionClick when question clicked', () => {
    render(<QuestionNav {...defaultProps} />)

    const question = screen.getByText(/What is TypeScript?/i)
    fireEvent.click(question)

    expect(defaultProps.onQuestionClick).toHaveBeenCalledWith('q2')
  })

  test('calls onCollapse when collapse button clicked', () => {
    const onCollapse = jest.fn()
    render(<QuestionNav {...defaultProps} onCollapse={onCollapse} />)

    const collapseBtn = screen.getByTitle(/Collapse/i)
    fireEvent.click(collapseBtn)

    expect(onCollapse).toHaveBeenCalledTimes(1)
  })

  test('calls onExpand when expand button clicked in collapsed state', () => {
    const onExpand = jest.fn()
    render(<QuestionNav {...defaultProps} collapsed={true} onExpand={onExpand} />)

    const expandBtn = screen.getByTitle(/Questions/i)
    fireEvent.click(expandBtn)

    expect(onExpand).toHaveBeenCalledTimes(1)
  })

  test('has correct position when chatCollapsed is false', () => {
    const { container } = render(<QuestionNav {...defaultProps} chatCollapsed={false} />)

    const nav = container.firstChild
    expect(nav).toHaveClass('left-96') // left-96 = left: 384px
  })

  test('has correct position when chatCollapsed is true', () => {
    const { container } = render(<QuestionNav {...defaultProps} chatCollapsed={true} />)

    const nav = container.firstChild
    expect(nav).toHaveClass('left-12') // left-12 = left: 48px
  })
})
```

### Test Execution Commands

#### Run all tests:
```bash
cd frontend
npm test
```

#### Run tests in watch mode (for development):
```bash
npm run test:watch
```

#### Run tests with coverage:
```bash
npm test -- --coverage
```

#### Run specific test file:
```bash
npm test QuizEditor.test.tsx
```

#### Run tests in CI/CD:
```bash
npm test -- --ci --coverage --maxWorkers=2
```

### Coverage Requirements

Target minimum coverage for modified files:
- **Statements:** 80%
- **Branches:** 75%
- **Functions:** 80%
- **Lines:** 80%

### Test Success Criteria

All tests must pass with:
✅ Chat panel collapse/expand functionality
✅ Question nav collapse/expand functionality
✅ Main content margin calculations (all 4 combinations)
✅ QuickMenu dropdown open/close/actions
✅ Question navigation clicks
✅ Position updates based on chat collapse state
✅ No TypeScript compilation errors

### Integration with CI/CD

Add to `.github/workflows/test.yml` or similar:
```yaml
- name: Run Frontend Tests
  run: |
    cd frontend
    npm test -- --ci --coverage
```

## Potential Issues & Solutions

**Issue 1: Content too narrow on smaller screens**
- Solution: Add responsive breakpoint to hide panels or make them overlay-based
- Use `lg:ml-[640px] ml-0` with mobile toggles

**Issue 2: Z-index conflicts**
- Solution: Clear hierarchy: Chat (50) > Nav (40) > Modals (50) > Content (base)
- History modal should use z-50+ to appear above panels

**Issue 3: Menu dropdown cut off**
- Solution: Position dropdown absolutely with proper containing block
- Use `absolute right-0 mt-2` with `z-50`

**Issue 4: Scrollbar visual clutter**
- Solution: Consider custom scrollbar styling (Tailwind scrollbar plugin)
- Or use `scrollbar-thin` utilities if available

## Success Criteria

✅ Chat panel always visible without toggle
✅ Question navigation always visible without toggle
✅ All three sections scroll independently
✅ Main content properly offset to not overlap panels
✅ Secondary actions consolidated in clean menu
✅ No TypeScript errors
✅ Responsive behavior acceptable
✅ Improved UX and usability over previous design
