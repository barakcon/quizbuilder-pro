# Phase 3 Implementation Plan: Time Travel + Thumbnails + Smart Batching

**Status:** Ready for implementation
**Estimated Complexity:** High (10 days)
**Dependencies:** Phase 2 complete ✅

**⚠️ IMPORTANT: Before starting implementation, the OpenAPI contracts file must be updated to reflect:**
- New GET /api/quizzes/{id}/history endpoint
- Updated Quiz/QuizSummary models with thumbnail field
- New EventHistoryResponse, QuizEvent, and EventSummary schemas

---

## Executive Summary

Phase 3 adds comprehensive time travel (undo/redo), visual history sidebar, emoji thumbnails, smart batching, and "last updated" timestamps. The implementation uses **event sourcing lite** with full snapshots, building naturally on the existing command pattern architecture.

### Key Features

1. **Time Travel**
   - Undo/Redo buttons in quiz editor (icon-based, instant frontend navigation)
   - History sidebar showing all changes with summaries
   - Explicit "Restore Here" button with banner when viewing history
   - Frontend computes diff and sends regular commands (no special restore endpoint)

2. **Smart Batching**
   - Remove individual "Save Question" buttons
   - Single "Save All" button
   - Auto-save when navigating away
   - Visual dirty state indicators

3. **Thumbnails**
   - Emoji thumbnails for quizzes
   - Emoji picker UI
   - Auto-generated patterns from title (default)

4. **Timestamps**
   - "Last updated [time]" on quiz cards
   - Relative time formatting ("2h ago")

---

## Architecture Overview

### Event Store Design

**Core Principle:** Full snapshots (snapshot_before + snapshot_after) for simplicity and O(1) state retrieval.

```
QuizEvent {
  id: UUID
  quiz_id: UUID
  timestamp: datetime
  action: string ("add_question", "update_title", etc.)
  payload: dict (original command)
  snapshot_before: dict (full quiz state before)
  snapshot_after: dict (full quiz state after)
  summary: EventSummary (for UI display)
  is_rollback: bool
  batch_id: UUID | None (for grouping)
}

EventSummary {
  description: string ("Added question")
  questions_added: int
  questions_deleted: int
  questions_modified: int
  title_changed: bool
}
```

### Data Flow

```
1. User action → Command → Backend
2. Capture snapshot_before (copy quiz state)
3. Execute command mutation
4. Capture snapshot_after (updated quiz state)
5. Generate summary (diff between states)
6. Record event in event_store
7. Return response with event_id
```

---

## Implementation Sequence

### Phase 3A: Event Store Foundation (Days 1-2)

**New Files:**
- `backend/app/models/event.py` - Event models (QuizEvent, EventSummary, EventHistoryResponse)
- `backend/app/services/event_store.py` - EventStore service class

**Modified Files:**
- `backend/app/services/commands.py` - Integrate event recording

**Tasks:**
1. Create QuizEvent and EventSummary Pydantic models
2. Implement EventStore class with in-memory storage
3. Add methods: record_event(), get_history(), get_event(), get_state_at_event()
4. Implement _generate_summary() to diff before/after states
5. Modify execute_command() to capture snapshots and record events
6. Write unit tests for event_store (10 tests)

**Checkpoint:** Commands record events, history queryable via event_store.get_history()

### Phase 3B: History API (Day 3)

**Modified Files:**
- `backend/app/api/quizzes.py` - Add 1 new endpoint

**Tasks:**
1. Create GET /api/quizzes/{id}/history endpoint
2. Return EventHistoryResponse with current quiz + events array
3. Events ordered newest-first (index 0 = latest)
4. Write integration tests for history API (3 tests: get history, empty history, history after commands)

**Checkpoint:** History API working, returns quiz + events

### Phase 3C: Thumbnail System (Day 4)

**Modified Files:**
- `backend/app/models/quiz.py` - Add thumbnail field
- `backend/app/models/command.py` - Add UpdateThumbnailPayload
- `backend/app/services/commands.py` - Handle thumbnail command

**New Files:**
- `backend/app/utils/thumbnail.py` - Generate pattern from title

**Tasks:**
1. Add `thumbnail: str | None` to Quiz model
2. Add `thumbnail: str | None` to QuizSummary
3. Add `updated_at: datetime` to QuizSummary (already exists in Quiz)
4. Create UpdateThumbnailPayload command
5. Implement generate_thumbnail_pattern() function (emoji palette)
6. Update command handler to process thumbnail updates
7. Write tests for thumbnail functionality

**Checkpoint:** Thumbnails work in backend, tests passing

### Phase 3D: Frontend History UI (Days 5-6)

**New Files:**
- `frontend/src/components/HistorySidebar.tsx` - History UI
- `frontend/src/utils/thumbnail.ts` - Pattern generation + time formatting
- `frontend/src/utils/historyDiff.ts` - Compute diff between states

**Modified Files:**
- `frontend/src/components/QuizEditor.tsx` - Add undo/redo, history banner
- `frontend/src/api/client.ts` - Add history API method
- `frontend/src/api/types.ts` - Add event types

**Tasks:**
1. Create HistorySidebar component (slide-in from right)
2. Display events with descriptions and change summaries
3. Add icon-based Undo (↶) and Redo (↷) buttons to QuizEditor header
4. Implement instant undo/redo (frontend navigation, no API calls)
5. Add "History" button to open sidebar
6. Create banner when viewing history with "Restore Here" and "Back to Latest" buttons
7. Implement computeDiff() to calculate commands needed for restoration
8. Add loading overlay during restore
9. Create formatRelativeTime() utility
10. Handle loading states and errors
11. Write component tests

**Checkpoint:** History visible, instant undo/redo works, restore with banner functional

### Phase 3E: Frontend Thumbnail UI (Day 7)

**New Files:**
- `frontend/src/components/EmojiPicker.tsx` - Emoji selection UI

**Modified Files:**
- `frontend/src/components/QuizList.tsx` - Display thumbnails
- `frontend/src/components/QuizEditor.tsx` - Add thumbnail button
- `frontend/src/api/types.ts` - Add thumbnail to Quiz/QuizSummary

**Tasks:**
1. Create EmojiPicker component (grid of emojis)
2. Implement generateThumbnailPattern() in frontend
3. Add thumbnail display to QuizList cards (replace hardcoded 📝)
4. Add thumbnail button to QuizEditor header
5. Add "Last updated [time]" to QuizList cards
6. Implement emoji selection and update
7. Add "Use auto-generated pattern" option
8. Write component tests

**Checkpoint:** Thumbnails fully functional, displayed everywhere

### Phase 3F: Smart Batching (Day 8)

**Modified Files:**
- `frontend/src/components/QuizEditor.tsx` - Major refactor
- `frontend/src/components/QuestionCard.tsx` - Remove save button
- `backend/app/models/event.py` - Add batch_id field

**Tasks:**
1. Remove "Save Question" button from QuestionCard
2. Add onChange prop to QuestionCard for live editing
3. Track dirty questions in QuizEditor state (Set<string>)
4. Add "Save All" button with dirty count indicator
5. Implement saveAllChanges() to batch commands
6. Add useEffect cleanup to auto-save on navigation
7. Add visual indicator for unsaved changes (yellow badge)
8. Add batch_id support to commands
9. Update event_store to group by batch_id
10. Write tests for batching behavior

**Checkpoint:** Save behavior matches requirements, auto-save works

### Phase 3G: Polish & E2E (Days 9-10)

**New Files:**
- `backend/tests/integration/test_phase3_e2e.py` - E2E scenarios

**Tasks:**
1. Improve loading states and animations
2. Optimize history query performance
3. Add error boundaries
4. Write E2E test: test_time_travel_flow()
5. Write E2E test: test_thumbnail_system()
6. Write E2E test: test_smart_batching()
7. Write E2E test: test_restore_via_diff()
8. Performance testing (history view <50ms)
9. Update README and documentation
10. Create PHASE_3_COMPLETE.md

**Checkpoint:** Phase 3 complete, all tests passing

---

## Critical Files to Create/Modify

### Backend (Create - 3 files)
1. `backend/app/models/event.py` - Event data models
2. `backend/app/services/event_store.py` - Event store service (core logic)
3. `backend/app/utils/thumbnail.py` - Thumbnail pattern generation

### Backend (Modify - 4 files)
1. `backend/app/models/quiz.py` - Add thumbnail field
2. `backend/app/models/command.py` - Add UpdateThumbnailPayload
3. `backend/app/services/commands.py` - Integrate event recording
4. `backend/app/api/quizzes.py` - Add 4 new endpoints

### Frontend (Create - 4 files)
1. `frontend/src/components/HistorySidebar.tsx` - History UI component
2. `frontend/src/components/EmojiPicker.tsx` - Emoji selection UI
3. `frontend/src/utils/thumbnail.ts` - Pattern generation + time utils
4. `frontend/src/utils/historyDiff.ts` - Compute diff for restoration

### Frontend (Modify - 5 files)
1. `frontend/src/components/QuizEditor.tsx` - Major refactor (undo/redo, save all, history)
2. `frontend/src/components/QuizList.tsx` - Display thumbnails and timestamps
3. `frontend/src/components/QuestionCard.tsx` - Remove save button, add onChange
4. `frontend/src/api/client.ts` - Add history API methods
5. `frontend/src/api/types.ts` - Add event types

**Total:** 16 files (7 new, 9 modified)

---

## API Endpoints

### New Endpoints

**Only 1 new endpoint:**

```
GET /api/quizzes/{quiz_id}/history
  Returns: EventHistoryResponse {
    quiz: Quiz,           // Current live state
    events: QuizEvent[]   // Full history array (newest first, index 0 = latest)
  }
  Purpose: Get current quiz + full event history for time travel
```

### Restoration (No Special Endpoint!)

**Restoration uses existing `POST /api/quizzes/{quiz_id}/cmd`:**
- Frontend computes diff between current state and target state
- Sends regular commands (delete_question, update_title, etc.)
- All commands share same `batch_id` for grouping
- History shows actual operations, not generic "restore"

**Example:**
```
User restores to state with 1 question (current has 3):
1. Frontend computes: need to delete Q2 and Q3
2. Sends: DELETE question Q2 (batch_id=abc)
3. Sends: DELETE question Q3 (batch_id=abc)
4. History shows: "Deleted question" twice (grouped by batch_id)
```

### Modified Responses

**QuizSummary now includes:**
- `updated_at: datetime` (already existed)
- `thumbnail: str | None` (new)

**Command execution:**
- Now records events in event_store
- Returns real event_id (linked to stored event)

---

## UX Flow Examples

### Undo/Redo Flow (Instant Frontend Navigation)

```
User journey:
1. User adds 3 questions (quiz has Q1, Q2, Q3)
2. Clicks Undo (↶) → Instantly see 2 questions (Q1, Q2) [No API call]
3. Clicks Undo (↶) → Instantly see 1 question (Q1) [No API call]
4. Banner appears: "Viewing history from 5m ago" with "Restore Here" button
5. User clicks "Restore Here" → Loading overlay appears
6. Frontend computes diff: needs to delete Q2 and Q3
7. Sends DELETE Q3, DELETE Q2 with same batch_id
8. History shows new events: "Deleted question" (grouped by batch)
9. Banner disappears, back to live editing
```

### History Sidebar Flow

```
User journey:
1. User clicks "📜 History" button
2. Sidebar slides in from right
3. Shows list of events (newest first):
   - "Added question" (2m ago) [+1 added]
   - "Updated title to 'Geography Quiz'" (5m ago)
   - "Added question" (10m ago) [+1 added]
4. User clicks event from 5m ago
5. Quiz editor instantly updates to show that state (1 question only)
6. Banner appears: "Viewing history from 5m ago"
7. User clicks "Restore Here" in banner
8. Loading overlay: "Restoring..."
9. Frontend sends DELETE commands for Q2 and Q3 (batch_id=xyz)
10. History refreshes, shows new events: "Deleted question" (2 entries, grouped)
11. Banner disappears, editing Q1
```

### Smart Batching Flow

```
User journey:
1. User edits Question 1 text → Yellow "Unsaved" badge appears
2. User edits Question 2 answers → Badge appears on Q2
3. User clicks "Save All (2)" button → Both questions saved
4. User edits Question 3
5. User clicks back button → Auto-save triggers
6. Navigation completes with all changes saved
```

### Thumbnail Flow

```
User journey:
1. User clicks current emoji thumbnail in editor header
2. Emoji picker opens below button
3. Grid shows 50+ emojis organized by category
4. User clicks 🎯
5. Quiz thumbnail updates immediately
6. QuizList shows 🎯 instead of auto-generated pattern
7. User clicks thumbnail again, then "Use auto-generated pattern"
8. Thumbnail becomes pattern based on title hash
```

---

## Testing Strategy

All tests are automated. No manual testing required.

### Backend Unit Tests (15 tests)

**File: `backend/tests/unit/test_event_store.py` (10 tests)**
1. `test_record_event_creates_event_with_snapshots()` - Verify event recorded with before/after snapshots
2. `test_get_history_returns_newest_first()` - Verify ordering (index 0 = latest)
3. `test_get_history_empty_quiz()` - New quiz returns empty events array
4. `test_get_event_by_id()` - Retrieve specific event by ID
5. `test_generate_summary_detects_question_added()` - Summary shows +1 question
6. `test_generate_summary_detects_question_deleted()` - Summary shows -1 question
7. `test_generate_summary_detects_question_modified()` - Summary shows modified count
8. `test_generate_summary_detects_title_change()` - Summary shows title changed
9. `test_batch_id_groups_commands()` - Events with same batch_id are grouped
10. `test_event_store_handles_multiple_quizzes()` - Separate histories per quiz

**File: `backend/tests/unit/test_thumbnail.py` (5 tests)**
1. `test_generate_thumbnail_pattern_deterministic()` - Same title = same pattern
2. `test_generate_thumbnail_pattern_different_titles()` - Different titles = different patterns
3. `test_generate_thumbnail_pattern_uses_emoji_only()` - Output is valid emoji
4. `test_thumbnail_command_updates_quiz()` - UpdateThumbnailPayload works
5. `test_thumbnail_none_allowed()` - Can set thumbnail to None

### Backend Integration Tests (8 tests)

**File: `backend/tests/integration/test_history_api.py` (8 tests)**
1. `test_get_history_endpoint_returns_quiz_and_events()` - Response structure correct
2. `test_get_history_newest_first_ordering()` - Index 0 is most recent event
3. `test_get_history_empty_for_new_quiz()` - New quiz has empty events array
4. `test_get_history_after_multiple_commands()` - All commands recorded
5. `test_get_history_includes_full_snapshots()` - snapshot_before and snapshot_after present
6. `test_get_history_404_for_nonexistent_quiz()` - Proper error handling
7. `test_history_includes_batch_id()` - Batched commands share batch_id
8. `test_history_summaries_accurate()` - EventSummary fields match actual changes

### Frontend Unit Tests (12 tests)

**File: `frontend/src/utils/historyDiff.test.ts` (5 tests)**
1. `test_computeDiff_detects_title_change()` - Returns UpdateTitle command
2. `test_computeDiff_detects_deleted_questions()` - Returns DeleteQuestion commands
3. `test_computeDiff_detects_added_questions()` - Returns AddQuestion commands
4. `test_computeDiff_detects_modified_questions()` - Returns UpdateQuestion commands
5. `test_computeDiff_empty_when_identical()` - No commands if states match

**File: `frontend/src/components/HistorySidebar.test.tsx` (3 tests)**
1. `test_renders_events_newest_first()` - Display order correct
2. `test_click_event_updates_view_position()` - Navigation works
3. `test_event_summaries_display_correctly()` - Shows +N/-N counts

**File: `frontend/src/components/QuizEditor.test.tsx` (4 tests)**
1. `test_undo_button_increments_view_position()` - State updates correctly
2. `test_redo_button_decrements_view_position()` - State updates correctly
3. `test_banner_shows_when_viewing_history()` - Banner appears at correct time
4. `test_restore_button_calls_computeDiff_and_sends_commands()` - Restoration flow

### E2E Automated Tests (5 tests)

**File: `backend/tests/e2e/test_quiz_history.py` (5 tests)**

All E2E tests use pytest with API client, no manual interaction.

1. `test_time_travel_undo_redo_restore_flow()`
   - Create quiz, add 3 questions via API
   - GET /history, verify 3 events
   - Simulate undo by computing diff to event[1]
   - Send DELETE command for Q3 with batch_id
   - GET /history, verify new event with batch_id
   - Verify quiz now has 2 questions

2. `test_thumbnail_lifecycle()`
   - Create quiz, verify thumbnail is None
   - Send UpdateThumbnail command with emoji
   - Verify quiz.thumbnail updated
   - Send UpdateThumbnail command with None
   - Verify thumbnail cleared

3. `test_smart_batching_multiple_edits()`
   - Create quiz with 2 questions
   - Generate batch_id
   - Send UpdateQuestion for Q1 with batch_id
   - Send UpdateQuestion for Q2 with same batch_id
   - GET /history, verify both events have same batch_id
   - Verify EventSummary shows 2 modified questions

4. `test_restore_via_diff_sends_correct_commands()`
   - Create quiz, add 5 questions
   - Capture state at question 2 (from history)
   - Compute diff between current (5Q) and target (2Q)
   - Verify diff contains 3 DELETE commands
   - Send commands with batch_id
   - Verify final state matches target state

5. `test_history_accuracy_and_snapshots()`
   - Create quiz
   - Add question → Verify event has snapshot_before (0Q) and snapshot_after (1Q)
   - Update title → Verify snapshots show title change
   - Delete question → Verify snapshots show question removed
   - For each event, verify snapshots match actual states

### Test Execution

**Run all tests:**
```bash
cd backend
pytest -v --cov=app --cov-report=term-missing
```

**Run specific test suites:**
```bash
pytest tests/unit/test_event_store.py -v
pytest tests/unit/test_thumbnail.py -v
pytest tests/integration/test_history_api.py -v
pytest tests/e2e/test_quiz_history.py -v
```

**Frontend tests:**
```bash
cd frontend
npm test
```

**Target Coverage:** Maintain 95%+ overall, 100% for new modules (event_store, thumbnail)

---

## Performance Considerations

### Event Store Memory Usage
- Per event: ~2.2KB (metadata + 2 snapshots)
- Per quiz (100 events): ~220KB
- Acceptable for in-memory Phase 3
- Future: Archive old events, snapshot every N events

### History Query
- Current: O(n) where n = event count
- Optimization: Pagination (limit/offset), frontend caching
- Target: <50ms for history view

### Frontend Bundle Size
- New components: ~5KB gzipped
- No new dependencies
- Acceptable impact

---

## Migration & Backward Compatibility

### Existing Endpoints
✅ No breaking changes to existing API

### New Fields
- `Quiz.thumbnail`: Optional, defaults to null
- `QuizSummary.updated_at`: Already existed
- `QuizSummary.thumbnail`: Optional, null for existing quizzes

### Frontend Graceful Degradation
If backend doesn't support history:
- Check for 404 on /history endpoint
- Hide undo/redo buttons
- Thumbnail picker still works

---

## Success Criteria

Phase 3 is complete when:

✅ **Event Store**
- All commands record events with full snapshots
- History endpoint returns events newest-first
- Event summaries show accurate question changes

✅ **Undo/Redo**
- Undo (↶) button navigates back through history (instant, frontend-only)
- Redo (↷) button navigates forward (instant, frontend-only)
- Can navigate through 100+ events instantly
- No keyboard shortcuts (per requirements)
- Banner appears when viewing history with "Restore Here" option

✅ **History UI**
- Sidebar shows all changes with descriptions (newest first)
- Each entry shows questions added/deleted/modified
- Clicking event navigates to that state (instant)
- Banner shows when viewing history
- "Restore Here" computes diff and sends regular commands
- Loading overlay during restore
- Smooth animations

✅ **Thumbnails**
- Emoji picker allows selection from 50+ emojis
- Auto-generated pattern from title (deterministic)
- Thumbnails display in QuizList
- "Last updated" timestamp shows relative time

✅ **Smart Batching**
- Individual save buttons removed
- "Save All" button shows dirty count
- Auto-save on navigation (useEffect cleanup)
- Dirty state visually indicated (yellow badge)
- Multiple edits batched with same batch_id

✅ **Testing**
- 95%+ test coverage maintained
- All E2E scenarios pass
- Performance <50ms for history view
- No regressions in existing features

✅ **Polish**
- Error handling graceful
- Loading states smooth
- Documentation updated (README, API docs)
- PHASE_3_COMPLETE.md written

---

## Risk Assessment

### High Risk
❌ None identified

### Medium Risk
⚠️ **Frontend state synchronization**
- Mitigation: Use existing Zustand patterns, comprehensive testing

⚠️ **Undo/Redo edge cases**
- Mitigation: Explicit handling for genesis/latest positions, thorough unit tests

### Low Risk
✅ **Memory usage** - Acceptable for Phase 3, clear migration path
✅ **Thumbnail validation** - Simple string validation, constrained by picker

---

## Development Commands

### Backend
```bash
cd backend
source venv/bin/activate

# Run all tests
pytest

# Run only Phase 3 tests
pytest tests/unit/test_event_store.py -v
pytest tests/integration/test_history_api.py -v

# Check coverage
pytest --cov=app --cov-report=html
```

### Frontend
```bash
cd frontend

# Type check
npm run type-check

# Build
npm run build

# Dev server
npm run dev
```

### Local Development
```bash
# Start backend
cd backend && uvicorn app.main:app --reload

# In another terminal, start frontend
cd frontend && npm run dev

# All testing is automated - see "Testing Strategy" section above
# Run pytest and npm test to verify all functionality
```

---

## Next Steps After Phase 3

**Phase 4: AI Co-Pilot**
- Architecture ready: Event IDs already track all changes
- Can show AI changes in history (marked as `created_by: "ai"`)
- User can undo AI suggestions
- Command pattern supports AI-generated commands

---

## Notes

This plan builds naturally on the existing command pattern. Key architectural decisions:

1. **Full snapshots** instead of event replay for simplicity
2. **Frontend-only undo/redo** for instant navigation (no API calls)
3. **Restoration via diff** - compute needed commands, send via existing endpoint
4. **Explicit restore** - user clicks "Restore Here" button (Option 3)
5. **Icons only** - ↶ / ↷ for undo/redo (no keyboard shortcuts)
6. **Emoji-only thumbnails** for simplicity (no file upload)
7. **Generated patterns** using emoji palette for defaults
8. **Smart batching** via frontend dirty tracking + useEffect cleanup
9. **Single endpoint** - only GET /history needed (zero new mutation endpoints)

The implementation is designed for incremental delivery - each sub-phase is independently testable and deployable.

### Why This Design is Better

**Simpler Backend:**
- 1 endpoint instead of 4 (GET /history only)
- No state tracking (no _current_position)
- No special restore logic
- All mutations go through existing command pattern

**Better UX:**
- Instant undo/redo (no network lag)
- Works offline for navigation
- Clear explicit restore (user in control)
- Loading overlay shows progress

**Better History:**
- Shows actual operations (not generic "restore")
- Batch grouping shows related changes
- Easier to understand what happened

**Frontend Benefits:**
- computeDiff() is pure function (easy to test)
- Full control over restoration logic
- Can optimize diff algorithm
- Composable with other features
