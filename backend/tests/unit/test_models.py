import pytest
from datetime import timezone
from pydantic import ValidationError

from app.models.quiz import Answer, Question, Quiz, QuizSummary, CreateQuizRequest


@pytest.mark.unit
def test_answer_strips_whitespace() -> None:
    answer = Answer(text="  Paris  ", is_correct=True)
    assert answer.text == "Paris"


@pytest.mark.unit
def test_answer_rejects_whitespace_only() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Answer(text="   ", is_correct=True)
    assert "Answer text cannot be empty or whitespace only" in str(exc_info.value)


@pytest.mark.unit
def test_answer_rejects_empty_string() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Answer(text="", is_correct=True)
    assert "String should have at least 1 character" in str(exc_info.value)


@pytest.mark.unit
def test_answer_generates_uuid() -> None:
    answer = Answer(text="Paris", is_correct=True)
    assert answer.id is not None


@pytest.mark.unit
def test_question_strips_whitespace() -> None:
    answers = [
        {"text": "Paris", "is_correct": True},
        {"text": "London", "is_correct": False},
        {"text": "Berlin", "is_correct": False},
        {"text": "Madrid", "is_correct": False},
    ]
    question = Question(text="  What is the capital?  ", answers=answers)
    assert question.text == "What is the capital?"


@pytest.mark.unit
def test_question_rejects_whitespace_only() -> None:
    answers = [
        {"text": "Paris", "is_correct": True},
        {"text": "London", "is_correct": False},
        {"text": "Berlin", "is_correct": False},
        {"text": "Madrid", "is_correct": False},
    ]
    with pytest.raises(ValidationError) as exc_info:
        Question(text="   ", answers=answers)
    assert "Question text cannot be empty or whitespace only" in str(exc_info.value)


@pytest.mark.unit
def test_question_requires_exactly_4_answers() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Question(
            text="Question",
            answers=[{"text": "A", "is_correct": True}, {"text": "B", "is_correct": False}],
        )
    assert "List should have at least 4 items" in str(exc_info.value)


@pytest.mark.unit
def test_question_rejects_more_than_4_answers() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Question(
            text="Question",
            answers=[
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False},
                {"text": "E", "is_correct": False},
            ],
        )
    assert "List should have at most 4 items" in str(exc_info.value)


@pytest.mark.unit
def test_question_generates_uuid() -> None:
    answers = [
        {"text": "Paris", "is_correct": True},
        {"text": "London", "is_correct": False},
        {"text": "Berlin", "is_correct": False},
        {"text": "Madrid", "is_correct": False},
    ]
    question = Question(text="What is the capital?", answers=answers)
    assert question.id is not None


@pytest.mark.unit
def test_quiz_strips_title_whitespace() -> None:
    quiz = Quiz(title="  Geography 101  ")
    assert quiz.title == "Geography 101"


@pytest.mark.unit
def test_quiz_rejects_whitespace_only_title() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Quiz(title="   ")
    assert "Quiz title cannot be empty or whitespace only" in str(exc_info.value)


@pytest.mark.unit
def test_quiz_generates_uuid() -> None:
    quiz = Quiz(title="Test Quiz")
    assert quiz.id is not None


@pytest.mark.unit
def test_quiz_datetime_is_timezone_aware() -> None:
    quiz = Quiz(title="Test Quiz")
    assert quiz.created_at.tzinfo == timezone.utc
    assert quiz.updated_at.tzinfo == timezone.utc


@pytest.mark.unit
def test_quiz_defaults() -> None:
    quiz = Quiz(title="Test Quiz")
    assert quiz.questions == []


@pytest.mark.unit
def test_create_quiz_request() -> None:
    request = CreateQuizRequest(title="Test Quiz")
    assert request.title == "Test Quiz"
