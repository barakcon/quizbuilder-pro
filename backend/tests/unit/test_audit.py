"""Unit tests for audit logging functionality."""

from datetime import datetime
from uuid import uuid4

import pytest

from app.models.audit import AuditLogEntry, QuizSnapshot, RollbackRequest, RollbackResponse
from app.models.quiz import Quiz
from app.services.storage import InMemoryStorage


def test_quiz_snapshot_creation():
    """Test creating a quiz snapshot."""
    quiz = Quiz(title="Test Quiz")
    snapshot = QuizSnapshot(**quiz.model_dump())

    assert snapshot.id == quiz.id
    assert snapshot.title == quiz.title
    assert snapshot.questions == quiz.questions


def test_audit_log_entry_creation():
    """Test creating an audit log entry."""
    quiz = Quiz(title="Test Quiz")
    snapshot_before = QuizSnapshot(**quiz.model_dump())
    snapshot_after = QuizSnapshot(**quiz.model_dump())

    entry = AuditLogEntry(
        event_id=uuid4(),
        quiz_id=quiz.id,
        action="update_title",
        payload={"title": "New Title"},
        snapshot_before=snapshot_before,
        snapshot_after=snapshot_after,
        message="Title updated",
    )

    assert entry.quiz_id == quiz.id
    assert entry.action == "update_title"
    assert entry.user_type == "manual"
    assert entry.snapshot_before == snapshot_before
    assert entry.snapshot_after == snapshot_after


def test_storage_add_audit_entry():
    """Test adding audit entries to storage."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Test Quiz")
    snapshot = QuizSnapshot(**quiz.model_dump())

    entry = AuditLogEntry(
        event_id=uuid4(),
        quiz_id=quiz.id,
        action="create_quiz",
        payload={"title": "Test Quiz"},
        snapshot_before=snapshot,
        snapshot_after=snapshot,
    )

    storage.add_audit_entry(entry)
    log = storage.get_audit_log(quiz.id)

    assert len(log) == 1
    assert log[0].event_id == entry.event_id
    assert log[0].action == "create_quiz"


def test_storage_get_audit_log_order():
    """Test that audit log returns entries in reverse chronological order."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Test Quiz")
    snapshot = QuizSnapshot(**quiz.model_dump())

    entries = []
    for i in range(5):
        entry = AuditLogEntry(
            event_id=uuid4(),
            quiz_id=quiz.id,
            action=f"action_{i}",
            payload={},
            snapshot_before=snapshot,
            snapshot_after=snapshot,
        )
        entries.append(entry)
        storage.add_audit_entry(entry)

    log = storage.get_audit_log(quiz.id)

    # Should be in reverse order (most recent first)
    assert len(log) == 5
    assert log[0].action == "action_4"
    assert log[4].action == "action_0"


def test_storage_get_audit_log_limit():
    """Test audit log limit parameter."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Test Quiz")
    snapshot = QuizSnapshot(**quiz.model_dump())

    # Add 10 entries
    for i in range(10):
        entry = AuditLogEntry(
            event_id=uuid4(),
            quiz_id=quiz.id,
            action=f"action_{i}",
            payload={},
            snapshot_before=snapshot,
            snapshot_after=snapshot,
        )
        storage.add_audit_entry(entry)

    # Get only 3 most recent
    log = storage.get_audit_log(quiz.id, limit=3)

    assert len(log) == 3
    assert log[0].action == "action_9"
    assert log[2].action == "action_7"


def test_storage_get_audit_entry_by_id():
    """Test retrieving specific audit entry by event ID."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Test Quiz")
    snapshot = QuizSnapshot(**quiz.model_dump())

    event_id = uuid4()
    entry = AuditLogEntry(
        event_id=event_id,
        quiz_id=quiz.id,
        action="test_action",
        payload={},
        snapshot_before=snapshot,
        snapshot_after=snapshot,
    )
    storage.add_audit_entry(entry)

    retrieved = storage.get_audit_entry(quiz.id, event_id)

    assert retrieved is not None
    assert retrieved.event_id == event_id
    assert retrieved.action == "test_action"


def test_storage_get_audit_entry_not_found():
    """Test retrieving non-existent audit entry returns None."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Test Quiz")

    retrieved = storage.get_audit_entry(quiz.id, uuid4())

    assert retrieved is None


def test_storage_restore_snapshot():
    """Test restoring quiz from snapshot."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Original Title")

    # Create snapshot of original state
    snapshot = QuizSnapshot(**quiz.model_dump())

    # Modify quiz
    quiz.title = "Modified Title"
    storage.update_quiz(quiz)

    # Restore from snapshot
    restored = storage.restore_snapshot(quiz.id, snapshot)

    assert restored.title == "Original Title"
    assert restored.id == snapshot.id

    # Verify it's saved in storage
    retrieved = storage.get_quiz(quiz.id)
    assert retrieved.title == "Original Title"


def test_rollback_request_model():
    """Test RollbackRequest model."""
    event_id = uuid4()
    request = RollbackRequest(event_id=event_id)

    assert request.event_id == event_id


def test_rollback_response_model():
    """Test RollbackResponse model."""
    quiz = Quiz(title="Test Quiz")
    event_id = uuid4()

    response = RollbackResponse(
        success=True,
        quiz=quiz.model_dump(),
        rolled_back_to=event_id,
        message="Rollback successful",
    )

    assert response.success is True
    assert response.rolled_back_to == event_id
    assert response.message == "Rollback successful"


def test_audit_entry_preserves_answer_ids():
    """Test that snapshots preserve answer IDs correctly."""
    storage = InMemoryStorage()
    quiz = storage.create_quiz("Test Quiz")

    # Add question with specific answer IDs (must have exactly 4 answers)
    from app.models.quiz import Answer, Question

    q = Question(
        text="Test?",
        answers=[
            Answer(text="A", is_correct=True),
            Answer(text="B", is_correct=False),
            Answer(text="C", is_correct=False),
            Answer(text="D", is_correct=False),
        ],
    )
    quiz.questions.append(q)
    storage.update_quiz(quiz)

    # Create snapshot
    snapshot = QuizSnapshot(**quiz.model_dump())

    # Verify answer IDs are preserved in snapshot
    assert len(snapshot.questions) == 1
    assert len(snapshot.questions[0]["answers"]) == 4
    # Compare as strings since model_dump() serializes UUIDs
    assert str(snapshot.questions[0]["answers"][0]["id"]) == str(q.answers[0].id)
    assert str(snapshot.questions[0]["answers"][1]["id"]) == str(q.answers[1].id)
    assert str(snapshot.questions[0]["answers"][2]["id"]) == str(q.answers[2].id)
    assert str(snapshot.questions[0]["answers"][3]["id"]) == str(q.answers[3].id)

    # Restore and verify IDs match
    restored = storage.restore_snapshot(quiz.id, snapshot)
    assert str(restored.questions[0].answers[0].id) == str(q.answers[0].id)
    assert str(restored.questions[0].answers[1].id) == str(q.answers[1].id)
    assert str(restored.questions[0].answers[2].id) == str(q.answers[2].id)
    assert str(restored.questions[0].answers[3].id) == str(q.answers[3].id)
