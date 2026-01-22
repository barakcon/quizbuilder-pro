# Phase 2: UI/UX Design Mocks

**Created:** 2026-01-14
**Designer:** UI/UX Team
**Goal:** Visualize the modernized QuizBuilder Pro interface

---

## Design Philosophy

**Core Principles:**
- **Clean & Minimal** - Remove clutter, focus on content
- **Interactive & Responsive** - Smooth animations, instant feedback
- **Professional & Modern** - Match contemporary SaaS apps
- **Joyful** - Delightful micro-interactions, thoughtful details

**Inspiration:** Linear, Notion, Figma, Vercel Dashboard

---

## Color Palette

```
Primary (Indigo):
  50:  #EEF2FF  (backgrounds)
  100: #E0E7FF  (hover states)
  500: #6366F1  (primary actions)
  600: #4F46E5  (primary hover)
  700: #4338CA  (pressed state)

Neutral (Slate):
  50:  #F8FAFC  (page background)
  100: #F1F5F9  (card background)
  200: #E2E8F0  (borders)
  400: #94A3B8  (secondary text)
  600: #475569  (body text)
  900: #0F172A  (headings)

Semantic:
  Success: #10B981 (green)
  Error:   #EF4444 (red)
  Warning: #F59E0B (amber)
  Info:    #3B82F6 (blue)
```

---

## Typography

```
Font Family: Inter (system fallback: -apple-system, BlinkMacSystemFont, "Segoe UI")

Headings:
  H1: 32px/40px, font-weight: 700 (bold)
  H2: 24px/32px, font-weight: 600 (semibold)
  H3: 20px/28px, font-weight: 600 (semibold)

Body:
  Large:  16px/24px, font-weight: 400 (regular)
  Normal: 14px/20px, font-weight: 400 (regular)
  Small:  12px/16px, font-weight: 400 (regular)

Interactive:
  Button:  14px/20px, font-weight: 500 (medium)
  Link:    14px/20px, font-weight: 500 (medium)
```

---

## Mock 1: Navigation Header

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                                                                 │
│  [QB]  QuizBuilder Pro      Home    My Quizzes                 [Import] [+ New] │
│        ───────────────                                                          │
│  Logo    Brand                                                  Actions         │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

Details:
- Fixed header (sticky top, shadow on scroll)
- Logo: Stylized "QB" in gradient circle (indigo-500 → violet-500)
- Brand: "QuizBuilder Pro" - Inter 16px semibold, slate-900
- Nav items: Inter 14px medium, slate-600, hover: indigo-600
- Import button: Secondary style (slate-200 bg, slate-700 text)
- New button: Primary style (indigo-500 bg, white text)
- Height: 64px
- Background: white with 1px border-bottom (slate-200)
```

### Header States

**Default:**
```
[Import Quiz]    [+ New Quiz]
  ↑ secondary      ↑ primary
```

**On Hover:**
```
[Import Quiz]    [+ New Quiz]
  ↑ slate-300       ↑ indigo-600
    subtle lift      bold lift
```

**With Notification:**
```
[Import Quiz]    [+ New Quiz]  [Bell•]
                                  ↑
                               notification dot
```

---

## Mock 2: Quiz List Page (Empty State)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           HEADER (see above)                                    │
└─────────────────────────────────────────────────────────────────────────────────┘


                    ┌───────────────────────────────────┐
                    │                                   │
                    │         📚                        │
                    │                                   │
                    │    No quizzes yet                 │
                    │                                   │
                    │    Create your first quiz or      │
                    │    import an existing one         │
                    │                                   │
                    │    [+ Create Quiz]  [Import]      │
                    │                                   │
                    └───────────────────────────────────┘


Details:
- Empty state centered vertically and horizontally
- Icon: Large emoji or custom SVG (96px)
- Heading: Inter 20px semibold, slate-900
- Description: Inter 14px regular, slate-600
- Buttons: Primary (create) + Secondary (import)
- Background: slate-50 (subtle texture)
- Card: white background, rounded-xl, subtle shadow
```

---

## Mock 3: Quiz List Page (With Quizzes)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           HEADER (see above)                                    │
└─────────────────────────────────────────────────────────────────────────────────┘

    ┌─ Container (max-w-7xl, mx-auto, px-6, py-8) ───────────────────────────┐
    │                                                                         │
    │  My Quizzes                                    [Search] [Filter]       │
    │  ───────────                                                            │
    │  12 quizzes                                                             │
    │                                                                         │
    │  ┌─────────────────────┐  ┌─────────────────────┐  ┌──────────────┐  │
    │  │ Geography 101       │  │ Math Fundamentals   │  │ History Quiz │  │
    │  │                     │  │                     │  │              │  │
    │  │ 8 questions         │  │ 12 questions        │  │ 5 questions  │  │
    │  │ Created Jan 14      │  │ Created Jan 13      │  │ Created Jan  │  │
    │  │                     │  │                     │  │              │  │
    │  │ [Edit] [Export] [×] │  │ [Edit] [Export] [×] │  │ [Edit] [···] │  │
    │  └─────────────────────┘  └─────────────────────┘  └──────────────┘  │
    │                                                                         │
    │  ┌─────────────────────┐  ┌─────────────────────┐                     │
    │  │ Science Trivia      │  │ Pop Culture 2024    │                     │
    │  │                     │  │                     │                     │
    │  │ 10 questions        │  │ 15 questions        │                     │
    │  │ Created Jan 12      │  │ Created Jan 11      │                     │
    │  │                     │  │                     │                     │
    │  │ [Edit] [Export] [×] │  │ [Edit] [Export] [×] │                     │
    │  └─────────────────────┘  └─────────────────────┘                     │
    │                                                                         │
    └─────────────────────────────────────────────────────────────────────────┘

Details:
- Grid layout: 3 columns on desktop, 2 on tablet, 1 on mobile
- Cards:
  - White background
  - Rounded-lg (8px)
  - Border: 1px slate-200
  - Padding: 24px
  - Hover: Lift 2px, shadow-md, border-indigo-200
  - Transition: 200ms ease
- Title: Inter 18px semibold, slate-900
- Meta: Inter 13px regular, slate-500
- Actions:
  - Always visible on mobile
  - Visible on hover for desktop
  - Icon buttons with tooltips
- Gap: 24px between cards
```

### Card Hover State

```
┌─────────────────────────┐
│ Geography 101       ⭐  │  ← Favorite icon appears
│                         │
│ 8 questions             │
│ Created Jan 14          │
│ Last edited 2h ago      │  ← Additional info
│                         │
│ [Edit] [Export] [×]     │  ← Icons larger, colored
└─────────────────────────┘
   ↑ Card lifts 4px
     Shadow: 0 8px 16px rgba(0,0,0,0.1)
     Border: indigo-200
```

---

## Mock 4: Quiz Editor (Improved)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           HEADER (see above)                                    │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─ Breadcrumb ──────────────────────────────────────────────────────────────────┐
│  Home > My Quizzes > Geography 101                                            │
└───────────────────────────────────────────────────────────────────────────────┘

┌─ Editor Header ───────────────────────────────────────────────────────────────┐
│                                                                               │
│  [Geography 101] ✎                                 💾 Auto-saved · 2m ago    │
│  ───────────────                                                              │
│   ↑ Click to edit                                                             │
│                                                                               │
│  8 questions                    [Preview] [Export ⤓] [Share] [Delete]        │
│                                                                               │
└───────────────────────────────────────────────────────────────────────────────┘


    ┌─ Questions Container (max-w-4xl, mx-auto) ─────────────────────────────┐
    │                                                                         │
    │  ╔═══════════════════════════════════════════════════════════════════╗ │
    │  ║ [1]  What is the capital of France?                          [⋮] ║ │
    │  ║                                                                   ║ │
    │  ║      ○ London                                                     ║ │
    │  ║      ● Paris          ← Selected (green dot)                      ║ │
    │  ║      ○ Berlin                                                     ║ │
    │  ║      ○ Madrid                                                     ║ │
    │  ║                                                                   ║ │
    │  ║      💡 Explanation (optional)                                    ║ │
    │  ║      Paris has been France's capital since...                     ║ │
    │  ║                                                                   ║ │
    │  ║      [Save Changes]                                               ║ │
    │  ╚═══════════════════════════════════════════════════════════════════╝ │
    │                                                                         │
    │  ╔═══════════════════════════════════════════════════════════════════╗ │
    │  ║ [2]  What is the largest ocean?                              [⋮] ║ │
    │  ║                                                                   ║ │
    │  ║      ○ Atlantic                                                   ║ │
    │  ║      ● Pacific                                                    ║ │
    │  ║      ○ Indian                                                     ║ │
    │  ║      ○ Arctic                                                     ║ │
    │  ║                                                                   ║ │
    │  ╚═══════════════════════════════════════════════════════════════════╝ │
    │                                                                         │
    │  [+ Add Question]                                                       │
    │  ─────────────────                                                      │
    │  ↑ Dashed border card on hover                                          │
    │                                                                         │
    └─────────────────────────────────────────────────────────────────────────┘

Details:
- Breadcrumb: Inter 13px, slate-500, hover: indigo-600
- Title: Inline editable (click pencil or title)
- Auto-save indicator: Green dot + text
- Action buttons:
  - Preview: Opens modal with quiz preview
  - Export: Downloads JSON
  - Share: Future feature (copy link)
  - Delete: Danger button (red)
- Question cards:
  - White background
  - Border: 2px slate-200
  - Border-left: 4px indigo-500 (accent)
  - Padding: 24px
  - Margin-bottom: 24px
  - Shadow on hover
- Question number: Circle badge, indigo-500 bg
- Menu [⋮]: Shows edit/delete/duplicate/move options
- Radio buttons: Custom styled, green when correct
- Add button: Dashed border, indigo-500 on hover
```

### Question Card - Edit Mode

```
╔═══════════════════════════════════════════════════════════════════╗
║ [1]  [What is the capital of France?                        ] [×]║
║      ─────────────────────────────────────────────────────────   ║
║       ↑ Input with focus ring (indigo-500)                       ║
║                                                                   ║
║      ○ [London                                    ] [×]           ║
║      ● [Paris                                     ]               ║
║      ○ [Berlin                                    ] [×]           ║
║      ○ [Madrid                                    ] [×]           ║
║         ↑ Inputs appear on edit                                  ║
║                                                                   ║
║      💡 [Add explanation...]                                      ║
║                                                                   ║
║      ⚠️  Select exactly 1 correct answer                          ║
║      ↑ Validation message (yellow badge)                         ║
║                                                                   ║
║      [Cancel]  [Save Changes]                                    ║
║                 ↑ Disabled until valid                           ║
╚═══════════════════════════════════════════════════════════════════╝
```

### Question Card - Hover State

```
╔═══════════════════════════════════════════════════════════════════╗
║ [↕] [1]  What is the capital of France?                     [⋮] ║
║  ↑                                                            ↑   ║
║  Drag handle                                              Actions ║
║                                                                   ║
║      ○ London                                                     ║
║      ● Paris          [Edit]                                      ║
║      ○ Berlin          ↑ Quick edit button                        ║
║      ○ Madrid                                                     ║
╚═══════════════════════════════════════════════════════════════════╝
   ↑ Border changes to indigo-300
   ↑ Slight lift with shadow-lg
   ↑ Cursor: grab (when over drag handle)
```

---

## Mock 5: Create Quiz Modal (No Theme!)

```
         ┌─────────────────────────────────────────────────┐
         │                                         [×]     │
         │  Create New Quiz                                │
         │  ────────────────                               │
         │                                                 │
         │  Quiz Title *                                   │
         │  ┌───────────────────────────────────────────┐  │
         │  │ e.g., "World Geography Quiz"             │  │
         │  └───────────────────────────────────────────┘  │
         │                                                 │
         │  💡 You can add questions after creating        │
         │                                                 │
         │                                                 │
         │            [Cancel]    [Create Quiz]            │
         │                         ↑ Primary button        │
         │                                                 │
         └─────────────────────────────────────────────────┘
              ↑ Centered modal overlay
              ↑ Backdrop: rgba(0, 0, 0, 0.5) blur-sm

Details:
- Modal: 480px width, centered, white bg
- Backdrop: Click to close (with animation)
- Close button [×]: Top-right, hover: red
- Title: Inter 20px semibold, slate-900
- Input:
  - Border: 1px slate-300
  - Focus: Ring-2 indigo-500
  - Placeholder: slate-400
  - Height: 44px
  - Padding: 12px
- Hint: Inter 13px, slate-500, italic
- Buttons:
  - Cancel: Secondary (slate-200 bg)
  - Create: Primary (indigo-500 bg, disabled until valid)
- Animation: Scale-in from 95% with fade
- No theme field! (Simplified)
```

---

## Mock 6: Import Quiz Modal (Drag & Drop)

```
         ┌───────────────────────────────────────────────────────┐
         │                                                  [×]  │
         │  Import Quiz                                          │
         │  ───────────                                          │
         │                                                       │
         │  ┌─────────────────────────────────────────────────┐  │
         │  │                                                 │  │
         │  │              📤                                 │  │
         │  │                                                 │  │
         │  │         Drag & drop JSON file here             │  │
         │  │         or [Browse Files]                       │  │
         │  │                                                 │  │
         │  │         Accepts: .json files                    │  │
         │  │         Max size: 5MB                           │  │
         │  │                                                 │  │
         │  └─────────────────────────────────────────────────┘  │
         │   ↑ Dashed border (indigo-300), rounded-lg            │
         │                                                       │
         │  Recent Imports:                                      │
         │  • Geography 101.json (2 days ago)                    │
         │  • Math Quiz.json (5 days ago)                        │
         │                                                       │
         │                              [Cancel]                 │
         │                                                       │
         └───────────────────────────────────────────────────────┘

With File Selected:
         ┌───────────────────────────────────────────────────────┐
         │                                                  [×]  │
         │  Import Quiz                                          │
         │  ───────────                                          │
         │                                                       │
         │  ┌─────────────────────────────────────────────────┐  │
         │  │ 📄 geography-quiz.json                          │  │
         │  │ ──────────────────────                          │  │
         │  │                                                 │  │
         │  │ ✓ Valid quiz file                              │  │
         │  │ • Title: "World Geography"                      │  │
         │  │ • Questions: 12                                 │  │
         │  │ • Size: 2.4 KB                                  │  │
         │  │                                        [Remove] │  │
         │  └─────────────────────────────────────────────────┘  │
         │                                                       │
         │                     [Cancel]  [Import Quiz]           │
         │                                ↑ Primary, enabled     │
         │                                                       │
         └───────────────────────────────────────────────────────┘

With Error:
         ┌───────────────────────────────────────────────────────┐
         │                                                  [×]  │
         │  Import Quiz                                          │
         │                                                       │
         │  ┌─────────────────────────────────────────────────┐  │
         │  │ 📄 invalid-quiz.json                            │  │
         │  │ ──────────────────                              │  │
         │  │                                                 │  │
         │  │ ❌ Invalid quiz format                          │  │
         │  │                                                 │  │
         │  │ • Missing required field: "title"               │  │
         │  │ • Question 3 has only 3 answers (needs 4)       │  │
         │  │                                                 │  │
         │  │ [View Details]                      [Remove]    │  │
         │  └─────────────────────────────────────────────────┘  │
         │   ↑ Red border                                        │
         │                                                       │
         │                                      [Try Another]    │
         │                                                       │
         └───────────────────────────────────────────────────────┘

Details:
- Drag zone:
  - Border: 2px dashed indigo-300
  - Background: indigo-50
  - On drag over: indigo-100, border-solid
  - Height: 200px
- File preview card:
  - White bg, border-l-4 (green for valid, red for error)
  - Shows parsed info
  - Clear validation messages
- Recent imports: Clickable, re-import quickly
- Animation: Smooth file upload progress bar
```

---

## Mock 7: Export Success Toast

```
                    ╔═══════════════════════════════════════╗
                    ║  ✓  Quiz exported successfully       ║
                    ║     geography-quiz.json downloaded   ║
                    ╚═══════════════════════════════════════╝
                                    ↑
                    Appears top-right, auto-dismiss 3s
                    Green accent, white bg, shadow-xl
                    Slides in from right with bounce

Hover State:
                    ╔═══════════════════════════════════════╗
                    ║  ✓  Quiz exported successfully   [×] ║
                    ║     geography-quiz.json downloaded   ║
                    ║     [Open File] [Export Another]     ║
                    ╚═══════════════════════════════════════╝
                                    ↑
                    Close button + actions appear on hover
                    Pause auto-dismiss while hovering
```

---

## Mock 8: Loading States

### Skeleton Loader (Quiz List)
```
┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓        │  │ ▓▓▓▓▓▓▓▓▓▓▓        │  │ ▓▓▓▓▓▓▓▓▓▓▓        │
│                     │  │                     │  │                     │
│ ▓▓▓▓▓▓              │  │ ▓▓▓▓▓▓              │  │ ▓▓▓▓▓▓              │
│ ▓▓▓▓▓▓▓▓▓           │  │ ▓▓▓▓▓▓▓▓▓           │  │ ▓▓▓▓▓▓▓▓▓           │
│                     │  │                     │  │                     │
└─────────────────────┘  └─────────────────────┘  └─────────────────────┘
 ↑ Animated shimmer effect (gradient moving left to right)
   Color: slate-200 → slate-300 → slate-200
```

### Button Loading State
```
[Importing Quiz...]     →    [● Importing Quiz...]    →    [✓ Imported!]
 ↑ Disabled                    ↑ Spinner animation          ↑ Success state
   opacity-70                    indigo-500                   green-500
```

### Progress Bar (File Upload)
```
Importing quiz...
╔════════════════════════════════════════════════════════════╗
║████████████████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░║  65%
╚════════════════════════════════════════════════════════════╝
 ↑ Smooth animation, indigo-500 → indigo-600 gradient
```

---

## Mock 9: Mobile Responsive

### Mobile Header
```
┌───────────────────────────────┐
│ ☰  QuizBuilder Pro      [+]  │
│ ↑                        ↑    │
│ Menu                   New    │
└───────────────────────────────┘

Menu Open:
┌───────────────────────────────┐
│ ←  QuizBuilder Pro            │
└───────────────────────────────┘
│ Home                          │
│ My Quizzes                    │
│ ──────────────────────         │
│ Import Quiz                   │
│ Settings                      │
│ Help                          │
│ ──────────────────────         │
│ Sign Out                      │
└───────────────────────────────┘
 ↑ Slide in from left
   Full screen overlay
```

### Mobile Quiz Card (Swipeable)
```
┌───────────────────────────────┐
│ ← Geography 101               │
│   ─────────────               │
│   8 questions                 │
│   Created Jan 14              │
│                               │
│   [Edit]  [Export]  [Delete]  │
└───────────────────────────────┘
 ↑ Swipe left: Shows delete (red)
   Swipe right: Shows edit (indigo)
   Tap: Opens editor
```

---

## Interactive Micro-Interactions

### 1. Button Press
```
Rest → Hover → Active → Rest
  100%   102%     98%    100%  (scale)

Animation: 150ms ease-out
```

### 2. Card Hover
```
Before:                After (on hover):
┌─────────┐           ┌─────────┐
│         │           │         │  ↑ Lifts 4px
│  Card   │    →      │  Card   │  ↑ Shadow grows
│         │           │         │  ↑ Border glows (indigo)
└─────────┘           └─────────┘

Animation: 200ms cubic-bezier(0.4, 0, 0.2, 1)
```

### 3. Success Checkmark
```
1. Line draws from center (200ms)
2. Bounces slightly (100ms)
3. Scales to normal (100ms)

    ✓  ← Animated path drawing
```

### 4. Drag & Drop
```
1. User drags file over zone
2. Zone background pulses (indigo-50 → indigo-100)
3. Border becomes solid
4. Icon bounces
5. On drop: Brief flash (green-100)
6. File preview slides in from top
```

### 5. Modal Open/Close
```
Open:
- Backdrop fades in (200ms)
- Modal scales from 95% to 100% (300ms)
- Modal fades from 0 to 100% (300ms)

Close:
- Modal scales from 100% to 95% (200ms)
- Modal fades out (200ms)
- Backdrop fades out (250ms)
```

### 6. Toast Notification
```
1. Slides in from right (300ms, ease-out)
2. Stays 3 seconds
3. On hover: Pause timer, show actions
4. Slides out to right (200ms)
```

---

## Accessibility Features

### Keyboard Navigation
```
Tab Order:
1. Skip to content
2. Logo → Home → My Quizzes → Import → New Quiz
3. Search → Filter
4. Quiz Cards (grid order)
5. Footer links

Shortcuts:
- / : Focus search
- n : New quiz
- i : Import quiz
- Esc: Close modal/cancel
- Enter: Submit form
- Space: Select/toggle
```

### Focus States
```
All interactive elements:
- 2px solid ring
- Color: indigo-500
- Offset: 2px
- Rounded to match element

Example Button:
┌──────────────────────────────┐
│        [Create Quiz]         │
└──────────────────────────────┘
        ↑ Focus ring visible
```

### Screen Reader Labels
```
<button aria-label="Create new quiz">
  <PlusIcon aria-hidden="true" />
</button>

<input
  aria-label="Quiz title"
  aria-describedby="title-hint"
  aria-required="true"
/>

<div role="alert" aria-live="polite">
  Quiz imported successfully
</div>
```

---

## Animation Timing

```
Micro:      100-200ms   (button press, toggle)
Standard:   200-300ms   (card hover, modal)
Emphasize:  300-500ms   (page transition, drag & drop)

Easing Functions:
- ease-out:     Quick start, slow end (buttons, cards)
- ease-in-out:  Smooth both ends (modals, pages)
- spring:       Bouncy natural feel (success states)
```

---

## Component Library Updates

### Button Variants

```typescript
// Primary
<Button variant="primary">Create Quiz</Button>
// Indigo-500 bg, white text, hover: indigo-600, active: indigo-700

// Secondary
<Button variant="secondary">Import</Button>
// Slate-200 bg, slate-700 text, hover: slate-300

// Danger
<Button variant="danger">Delete</Button>
// Red-500 bg, white text, hover: red-600

// Ghost
<Button variant="ghost">Cancel</Button>
// Transparent, hover: slate-100

// Sizes
<Button size="sm">Small</Button>    // 32px height
<Button size="md">Medium</Button>   // 40px height (default)
<Button size="lg">Large</Button>    // 48px height
```

### Input Component

```typescript
<Input
  label="Quiz Title"
  placeholder="Enter title..."
  hint="This will be visible to students"
  error="Title is required"
  leftIcon={<SearchIcon />}
  rightIcon={<CloseIcon />}
/>

// States: default, focus, error, disabled, success
// Auto-growing textarea variant
```

### Card Component

```typescript
<Card
  hoverable        // Lift on hover
  interactive      // Cursor pointer
  bordered         // Show border
  padding="lg"     // sm, md, lg
>
  Content
</Card>

// Variants: default, elevated (shadow), outlined
```

---

## Design Tokens (CSS Variables)

```css
:root {
  /* Spacing */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 16px;
  --space-lg: 24px;
  --space-xl: 32px;

  /* Radius */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 10px 15px rgba(0, 0, 0, 0.1);
  --shadow-xl: 0 20px 25px rgba(0, 0, 0, 0.15);

  /* Transitions */
  --transition-fast: 150ms ease-out;
  --transition-base: 200ms ease-out;
  --transition-slow: 300ms ease-out;

  /* Z-index */
  --z-dropdown: 1000;
  --z-modal: 2000;
  --z-toast: 3000;
  --z-tooltip: 4000;
}
```

---

## Prototype Flow

```
User Journey: Creating & Exporting a Quiz

1. Landing Page
   └─→ Click "New Quiz"

2. Create Modal (animated)
   └─→ Type "Geography 101"
   └─→ Click "Create"

3. Quiz Editor
   └─→ Click "Add Question"
   └─→ Fill in question + 4 answers
   └─→ Mark correct answer (green highlight)
   └─→ Click "Save" (success animation)
   └─→ Add 2 more questions

4. Export
   └─→ Click "Export" button
   └─→ Toast notification appears
   └─→ File downloads

5. Import (Verification)
   └─→ Go to Home
   └─→ Click "Import"
   └─→ Drag file to zone (highlight on hover)
   └─→ File validates (green checkmark)
   └─→ Click "Import"
   └─→ Redirects to editor
   └─→ Quiz matches original ✓
```

---

## Final Notes

**Performance Targets:**
- First Contentful Paint: < 1.5s
- Time to Interactive: < 3s
- Button response: < 100ms
- Page transition: < 300ms

**Browser Support:**
- Chrome 90+ ✓
- Firefox 88+ ✓
- Safari 14+ ✓
- Edge 90+ ✓

**Responsiveness:**
- Mobile: 320px - 767px
- Tablet: 768px - 1023px
- Desktop: 1024px+
- Large: 1920px+

**Testing Checklist:**
- [ ] All interactions feel snappy
- [ ] Animations don't jank
- [ ] Touch targets ≥ 44x44px
- [ ] Keyboard navigation works
- [ ] Screen reader tested
- [ ] Color contrast WCAG AA
- [ ] Works without JavaScript (progressive enhancement)

---

These mocks represent a **modern, professional, and delightful** UI that will make QuizBuilder Pro feel like a premium SaaS product. Ready to implement! 🎨✨
