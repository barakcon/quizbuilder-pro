"""Integration tests for time travel (undo/redo) functionality."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_demo_scenario_create_delete_edit_rollback():
    """
    E2E Demo Scenario:
    1. Create quiz with 3 questions
    2. Delete question 2
    3. Edit question 3
    4. Verify history shows all events
    5. Rollback to before delete
    6. Verify quiz has all 3 questions with original state
    """
    # Step 1: Create quiz
    response = client.post("/api/quizzes", json={"title": "Time Travel Test Quiz"})
    assert response.status_code == 201
    quiz_id = response.json()["id"]

    # Add 3 questions
    questions_data = []
    for i in range(1, 4):
        response = client.post(
            f"/api/quizzes/{quiz_id}/cmd",
            json={
                "payload": {
                    "action": "add_question",
                    "text": f"Question {i}?",
                    "explanation": f"Explanation {i}",
                    "answers": [
                        {"text": f"Answer A{i}", "is_correct": True},
                        {"text": f"Answer B{i}", "is_correct": False},
                        {"text": f"Answer C{i}", "is_correct": False},
                        {"text": f"Answer D{i}", "is_correct": False},
                    ],
                }
            },
        )
        assert response.status_code == 200
        questions_data.append(response.json())

    # Verify quiz has 3 questions
    response = client.get(f"/api/quizzes/{quiz_id}")
    quiz = response.json()
    assert len(quiz["questions"]) == 3
    question_2_id = quiz["questions"][1]["id"]
    question_3_id = quiz["questions"][2]["id"]
    question_3_original_text = quiz["questions"][2]["text"]

    # Step 2: Delete question 2
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={"payload": {"action": "delete_question", "question_id": question_2_id}},
    )
    assert response.status_code == 200
    event_before_edit = response.json()["event_id"]

    # Verify quiz has 2 questions
    response = client.get(f"/api/quizzes/{quiz_id}")
    quiz = response.json()
    assert len(quiz["questions"]) == 2

    # Step 3: Edit question 3 text
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "update_question",
                "question_id": question_3_id,
                "text": "Modified Question 3?",
            }
        },
    )
    assert response.status_code == 200

    # Verify question text is changed
    response = client.get(f"/api/quizzes/{quiz_id}")
    quiz = response.json()
    assert quiz["questions"][1]["text"] == "Modified Question 3?"

    # Step 4: Verify history shows all events
    response = client.get(f"/api/quizzes/{quiz_id}/history")
    assert response.status_code == 200
    history = response.json()

    assert history["quiz_id"] == quiz_id
    assert history["total_events"] >= 5  # 3 adds + 1 delete + 1 update

    # Events should be in reverse chronological order (most recent first)
    events = history["events"]
    assert events[0]["action"] == "update_question"
    assert events[1]["action"] == "delete_question"

    # Step 5: Rollback to before delete (after question 2 was added)
    response = client.post(
        f"/api/quizzes/{quiz_id}/rollback", json={"event_id": event_before_edit}
    )
    assert response.status_code == 200
    rollback_result = response.json()

    assert rollback_result["success"] is True
    assert rollback_result["rolled_back_to"] == event_before_edit
    assert rollback_result["message"] == "Quiz rolled back successfully"

    # Step 6: Verify quiz has all 3 questions with original state
    response = client.get(f"/api/quizzes/{quiz_id}")
    quiz = response.json()

    # Should have 3 questions again
    assert len(quiz["questions"]) == 3

    # Question 2 should be back
    question_ids = [q["id"] for q in quiz["questions"]]
    assert question_2_id in question_ids

    # Question 3 should have original text (not modified text)
    q3 = next(q for q in quiz["questions"] if q["id"] == question_3_id)
    assert q3["text"] == question_3_original_text

    # Verify rollback created a new audit entry
    response = client.get(f"/api/quizzes/{quiz_id}/history")
    history = response.json()
    latest_event = history["events"][0]
    assert latest_event["action"] == "rollback"
    assert latest_event["payload"]["target_event_id"] == event_before_edit


def test_rollback_preserves_answer_ids():
    """Test that rollback preserves answer IDs (critical for Phase 4 analytics)."""
    # Create quiz
    response = client.post("/api/quizzes", json={"title": "Answer ID Test"})
    quiz_id = response.json()["id"]

    # Add question
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Test Question?",
                "explanation": "Test",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        },
    )

    # Get original answer IDs
    response = client.get(f"/api/quizzes/{quiz_id}")
    original_answer_ids = [a["id"] for a in response.json()["questions"][0]["answers"]]

    # Modify question text (preserving answer IDs)
    response = client.get(f"/api/quizzes/{quiz_id}")
    question_id = response.json()["questions"][0]["id"]

    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "update_question",
                "question_id": question_id,
                "text": "Modified?",
            }
        },
    )
    update_event_id = response.json()["event_id"]

    # Rollback to the update event (which will restore state before the update)
    client.post(f"/api/quizzes/{quiz_id}/rollback", json={"event_id": update_event_id})

    # Verify answer IDs are preserved
    response = client.get(f"/api/quizzes/{quiz_id}")
    restored_answer_ids = [a["id"] for a in response.json()["questions"][0]["answers"]]

    assert restored_answer_ids == original_answer_ids


def test_history_endpoint_empty():
    """Test history endpoint with no events returns empty list."""
    # Create quiz (but don't execute any commands)
    response = client.post("/api/quizzes", json={"title": "Empty History"})
    quiz_id = response.json()["id"]

    response = client.get(f"/api/quizzes/{quiz_id}/history")
    assert response.status_code == 200
    history = response.json()

    assert history["quiz_id"] == quiz_id
    assert history["total_events"] == 0
    assert history["events"] == []


def test_history_endpoint_not_found():
    """Test history endpoint with non-existent quiz."""
    response = client.get("/api/quizzes/00000000-0000-0000-0000-000000000000/history")
    assert response.status_code == 404


def test_get_audit_entry_endpoint():
    """Test retrieving specific audit entry."""
    # Create quiz and execute command
    response = client.post("/api/quizzes", json={"title": "Audit Entry Test"})
    quiz_id = response.json()["id"]

    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={"payload": {"action": "update_title", "title": "New Title"}},
    )
    event_id = response.json()["event_id"]

    # Get specific entry
    response = client.get(f"/api/quizzes/{quiz_id}/history/{event_id}")
    assert response.status_code == 200

    entry = response.json()
    assert entry["event_id"] == event_id
    assert entry["action"] == "update_title"
    assert entry["snapshot_before"]["title"] == "Audit Entry Test"
    assert entry["snapshot_after"]["title"] == "New Title"


def test_rollback_nonexistent_event():
    """Test rollback with non-existent event ID."""
    response = client.post("/api/quizzes", json={"title": "Test"})
    quiz_id = response.json()["id"]

    response = client.post(
        f"/api/quizzes/{quiz_id}/rollback",
        json={"event_id": "00000000-0000-0000-0000-000000000000"},
    )
    assert response.status_code == 404


def test_history_limit_parameter():
    """Test history limit parameter works correctly."""
    # Create quiz
    response = client.post("/api/quizzes", json={"title": "Limit Test"})
    quiz_id = response.json()["id"]

    # Execute 10 commands
    for i in range(10):
        client.post(
            f"/api/quizzes/{quiz_id}/cmd",
            json={"payload": {"action": "update_title", "title": f"Title {i}"}},
        )

    # Get only 3 most recent
    response = client.get(f"/api/quizzes/{quiz_id}/history?limit=3")
    assert response.status_code == 200

    history = response.json()
    assert len(history["events"]) == 3
    assert history["events"][0]["snapshot_after"]["title"] == "Title 9"


def test_rollback_restores_state_before_event():
    """
    Test that rollback restores snapshot_before (state BEFORE the action).

    This is important for UX: when user clicks rollback on "Add Q2" event,
    they get the state BEFORE Q2 was added (i.e., just Q1).

    To restore to a state WITH a specific action, user must click the NEXT event.
    """
    # Create quiz
    response = client.post("/api/quizzes", json={"title": "Rollback Test"})
    quiz_id = response.json()["id"]

    # Add Q1
    client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Question 1?",
                "explanation": "Exp 1",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        },
    )

    # Add Q2 - this is the event we'll rollback to
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Question 2?",
                "explanation": "Exp 2",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        },
    )
    add_q2_event_id = response.json()["event_id"]

    # Add Q3
    client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Question 3?",
                "explanation": "Exp 3",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        },
    )

    # Verify we have 3 questions
    response = client.get(f"/api/quizzes/{quiz_id}")
    assert len(response.json()["questions"]) == 3

    # Rollback to "Add Q2" event
    # This should restore state BEFORE Q2 was added (just Q1)
    client.post(f"/api/quizzes/{quiz_id}/rollback", json={"event_id": add_q2_event_id})

    # Verify: quiz should have only 1 question (Q1)
    # NOT 2 questions - because rollback restores snapshot_before
    response = client.get(f"/api/quizzes/{quiz_id}")
    questions = response.json()["questions"]
    assert len(questions) == 1
    assert questions[0]["text"] == "Question 1?"


def test_rollback_of_rollback():
    """Test that rollback can be rolled back (rollback creates audit entry)."""
    # Create quiz and execute command
    response = client.post("/api/quizzes", json={"title": "Original"})
    quiz_id = response.json()["id"]

    # Update title
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={"payload": {"action": "update_title", "title": "Modified"}},
    )
    first_event_id = response.json()["event_id"]

    # Update again
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={"payload": {"action": "update_title", "title": "Modified Again"}},
    )

    # Rollback to first modification
    response = client.post(
        f"/api/quizzes/{quiz_id}/rollback", json={"event_id": first_event_id}
    )
    assert response.json()["quiz"]["title"] == "Original"

    # Get history - should include rollback event
    response = client.get(f"/api/quizzes/{quiz_id}/history")
    history = response.json()

    # Most recent should be rollback
    assert history["events"][0]["action"] == "rollback"
    rollback_event_id = history["events"][0]["event_id"]

    # Rollback the rollback
    response = client.post(
        f"/api/quizzes/{quiz_id}/rollback", json={"event_id": rollback_event_id}
    )

    # Quiz should be back to "Modified" state (before first rollback)
    assert response.json()["quiz"]["title"] == "Modified Again"
