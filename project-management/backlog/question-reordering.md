# Backlog: Question Reordering

**Status:** Deferred from Phase 4
**Priority:** Medium

---

## Overview

Add drag-and-drop functionality to reorder questions within a quiz. Users can drag questions in the navigation panel to change their order, with changes persisting immediately.

## Rationale for Deferral

- Phase 4 focus is on AI Co-Pilot core functionality (generation & editing)
- Reordering is useful but not essential for MVP
- Can be added in a future phase without affecting architecture
- Keeps Phase 4 scope lean and focused

---

## Features

### Navigation Panel Drag & Drop
- Each question has a drag handle (⋮⋮) on the left side
- Drag any question to a new position
- Visual feedback during drag (opacity, cursor changes)
- Drop zones indicated with blue top border
- Question numbers update automatically after reorder
- Changes persist via API call

### Implementation Requirements

**Backend:**
1. New endpoint: `POST /api/quizzes/{quiz_id}/reorder`
   - Body: `{"question_ids": ["uuid1", "uuid3", "uuid2", ...]}`
   - Returns: Updated quiz with new question order
   - Creates audit entry with action="reorder_questions"

**Frontend:**
1. Create `frontend/src/hooks/useDragAndDrop.ts`:
   ```typescript
   export function useDragAndDrop(quizId: string, questions: Question[]) {
     const handleDragStart = (e: DragEvent, questionId: string) => {
       e.dataTransfer.effectAllowed = 'move';
       e.dataTransfer.setData('questionId', questionId);
     };

     const handleDrop = async (e: DragEvent, targetQuestionId: string) => {
       const draggedId = e.dataTransfer.getData('questionId');
       const newOrder = reorderArray(questions, draggedId, targetQuestionId);
       updateQuestionsOrder(newOrder);  // Optimistic UI
       await apiClient.reorderQuestions(quizId, newOrder.map(q => q.id));
     };

     return { handleDragStart, handleDragOver, handleDrop };
   }
   ```

2. Update `QuestionNavItem.tsx`:
   ```tsx
   <div
     className="nav-item"
     draggable
     onDragStart={(e) => onDragStart(e, question.id)}
     onDrop={(e) => onDrop(e, question.id)}
   >
     <div className="drag-handle">⋮⋮</div>
     <div className="nav-item-content">
       {/* Question preview */}
     </div>
   </div>
   ```

**CSS Additions:**
```css
.drag-handle {
  color: #9ca3af;
  font-size: 1rem;
  cursor: grab;
  padding: 0.25rem;
}

.drag-handle:hover {
  color: #6366f1;
}

.nav-item.dragging {
  opacity: 0.5;
  cursor: grabbing;
}

.nav-item.drag-over {
  border-top: 2px solid #6366f1;
}
```

---

## User Stories

1. **As a quiz creator**, I want to reorder questions by dragging them in the navigation panel, so I can organize my quiz logically without editing question numbers manually.

2. **As a quiz creator**, I want visual feedback during drag operations, so I know where my question will be dropped.

3. **As a quiz creator**, I want reordering to be fast and seamless, so I can quickly iterate on quiz structure.

---

## Testing Requirements

**Backend Integration Tests:**
```python
def test_reorder_questions():
    quiz_id = create_test_quiz_with_3_questions()
    quiz = client.get(f"/api/quizzes/{quiz_id}").json()
    question_ids = [q["id"] for q in quiz["questions"]]

    # Reorder: move question 3 to position 1
    new_order = [question_ids[2], question_ids[0], question_ids[1]]
    response = client.post(f"/api/quizzes/{quiz_id}/reorder",
                          json={"question_ids": new_order})
    assert response.status_code == 200

    # Verify new order persisted
    updated_quiz = client.get(f"/api/quizzes/{quiz_id}").json()
    assert [q["id"] for q in updated_quiz["questions"]] == new_order

def test_reorder_creates_audit_entry():
    quiz_id = create_test_quiz_with_3_questions()
    # ... reorder logic ...
    history = client.get(f"/api/quizzes/{quiz_id}/history").json()
    assert history["events"][0]["action"] == "reorder_questions"
```

**Frontend Unit Tests:**
```typescript
describe('QuestionNav drag and drop', () => {
  it('reorders questions when dragged', async () => {
    const { getByTestId } = render(<QuestionNav questions={mockQuestions} />);
    const q1 = getByTestId('nav-item-q1');
    const q3 = getByTestId('nav-item-q3');

    fireEvent.dragStart(q3);
    fireEvent.drop(q1);

    expect(mockApiClient.reorderQuestions).toHaveBeenCalledWith(
      quizId,
      ['q3', 'q1', 'q2']
    );
  });

  it('shows visual feedback during drag', () => {
    const { getByTestId } = render(<QuestionNav questions={mockQuestions} />);
    const q1 = getByTestId('nav-item-q1');

    fireEvent.dragStart(q1);
    expect(q1).toHaveClass('dragging');

    fireEvent.dragEnd(q1);
    expect(q1).not.toHaveClass('dragging');
  });
});
```

---

## Technical Considerations

### Optimistic UI
- Update UI immediately on drop (don't wait for API response)
- Rollback on error with toast notification
- Shows "Reordering questions..." loading indicator

### Edge Cases
- Empty quiz (no questions to reorder)
- Single question (drag disabled)
- Network errors during reorder → rollback to previous order
- Concurrent modifications (optimistic update may conflict)

### Rollback Support
- Reorder creates audit entry like any other mutation
- Users can rollback reorder operations via history timeline
- Rollback restores previous question order

---

## Future Enhancements

**Phase 6+ Considerations:**
- Bulk reordering (select multiple questions, move together)
- Keyboard shortcuts (Alt+Up/Down to reorder)
- Undo/redo shortcuts (Cmd+Z for quick reorder undo)
- Preview mode: see question order before committing

---

## Related Items

- **Phase 4 (AI Co-Pilot):** Core AI functionality takes priority
- **BACKLOG_TOKEN_OPTIMIZATION.md:** Post-Phase 4 optimization strategies
- **Phase 3 (Time Travel):** Rollback system already supports reordering

---

## Implementation Checklist

When implementing this feature:

- [ ] Create backend reorder endpoint
- [ ] Add reorder command to command pattern
- [ ] Create audit entry for reorder actions
- [ ] Create useDragAndDrop hook
- [ ] Add drag handles to QuestionNavItem
- [ ] Implement drag event handlers
- [ ] Add CSS for drag feedback
- [ ] Write backend integration tests
- [ ] Write frontend unit tests
- [ ] Test optimistic UI rollback on error
- [ ] Update API documentation
- [ ] Verify rollback works for reorder operations

---

**Note:** This feature was initially planned for Phase 4 but deferred to keep the scope focused on AI functionality. It can be implemented independently in a future phase without architectural changes.
