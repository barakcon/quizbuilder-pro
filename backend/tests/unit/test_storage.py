import pytest
from datetime import datetime, timezone
from uuid import uuid4

from app.services.storage import InMemoryStorage
from app.models.quiz import Quiz


@pytest.fixture
def storage() -> InMemoryStorage:
    return InMemoryStorage()


@pytest.mark.unit
def test_create_quiz(storage: InMemoryStorage) -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    assert quiz.title == "Test Quiz"
    assert quiz.id is not None


@pytest.mark.unit
def test_get_quiz(storage: InMemoryStorage) -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    retrieved_quiz = storage.get_quiz(quiz.id)
    assert retrieved_quiz is not None
    assert retrieved_quiz.id == quiz.id
    assert retrieved_quiz.title == "Test Quiz"


@pytest.mark.unit
def test_get_quiz_not_found(storage: InMemoryStorage) -> None:
    non_existent_id = uuid4()
    quiz = storage.get_quiz(non_existent_id)
    assert quiz is None


@pytest.mark.unit
def test_list_quizzes(storage: InMemoryStorage) -> None:
    quiz1 = storage.create_quiz(title="Quiz 1")
    quiz2 = storage.create_quiz(title="Quiz 2")

    summaries = storage.list_quizzes()
    assert len(summaries) == 2
    assert summaries[0].question_count == 0
    assert summaries[1].question_count == 0


@pytest.mark.unit
def test_list_quizzes_empty(storage: InMemoryStorage) -> None:
    summaries = storage.list_quizzes()
    assert len(summaries) == 0


@pytest.mark.unit
def test_update_quiz_modifies_timestamp(storage: InMemoryStorage) -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    original_updated_at = quiz.updated_at

    quiz.title = "Updated Quiz"
    updated_quiz = storage.update_quiz(quiz)

    assert updated_quiz.updated_at > original_updated_at
    assert updated_quiz.title == "Updated Quiz"


@pytest.mark.unit
def test_delete_quiz(storage: InMemoryStorage) -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    result = storage.delete_quiz(quiz.id)
    assert result is True

    retrieved_quiz = storage.get_quiz(quiz.id)
    assert retrieved_quiz is None


@pytest.mark.unit
def test_delete_quiz_not_found(storage: InMemoryStorage) -> None:
    non_existent_id = uuid4()
    result = storage.delete_quiz(non_existent_id)
    assert result is False
