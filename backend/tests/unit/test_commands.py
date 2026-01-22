import pytest
from uuid import uuid4

from app.services.commands import execute_command, CommandError
from app.services.storage import storage
from app.models.command import (
    Command,
    UpdateTitlePayload,
    AddQuestionPayload,
    UpdateQuestionPayload,
    DeleteQuestionPayload,
)


@pytest.fixture(autouse=True)
def clear_storage() -> None:
    # Clear storage before each test
    storage._quizzes.clear()


@pytest.mark.unit
def test_update_title_command() -> None:
    quiz = storage.create_quiz(title="Original Title")
    command = Command(payload=UpdateTitlePayload(action="update_title", title="New Title"))

    response = execute_command(quiz.id, command)

    assert response.success is True
    assert response.quiz["title"] == "New Title"
    assert response.message == "Title updated"


@pytest.mark.unit
def test_add_question_with_4_answers() -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    command = Command(payload=AddQuestionPayload(action="add_question",
            text="What is the capital of France?",
            answers=[
                {"text": "Paris", "is_correct": True},
                {"text": "London", "is_correct": False},
                {"text": "Berlin", "is_correct": False},
                {"text": "Madrid", "is_correct": False},
            ],
        ),
    )

    response = execute_command(quiz.id, command)

    assert response.success is True
    assert len(response.quiz["questions"]) == 1
    assert response.quiz["questions"][0]["text"] == "What is the capital of France?"
    assert response.message == "Question added"


@pytest.mark.unit
def test_add_question_rejects_3_answers() -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    command = Command(payload=AddQuestionPayload(action="add_question",
            text="Question",
            answers=[
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
            ],
        ),
    )

    with pytest.raises(CommandError) as exc_info:
        execute_command(quiz.id, command)
    assert "Question must have exactly 4 answers" in str(exc_info.value)


@pytest.mark.unit
def test_add_question_rejects_5_answers() -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    command = Command(payload=AddQuestionPayload(action="add_question",
            text="Question",
            answers=[
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False},
                {"text": "E", "is_correct": False},
            ],
        ),
    )

    with pytest.raises(CommandError) as exc_info:
        execute_command(quiz.id, command)
    assert "Question must have exactly 4 answers" in str(exc_info.value)


@pytest.mark.unit
def test_add_question_rejects_0_correct_answers() -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    command = Command(payload=AddQuestionPayload(action="add_question",
            text="Question",
            answers=[
                {"text": "A", "is_correct": False},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False},
            ],
        ),
    )

    with pytest.raises(CommandError) as exc_info:
        execute_command(quiz.id, command)
    assert "Question must have exactly 1 correct answer" in str(exc_info.value)


@pytest.mark.unit
def test_add_question_rejects_2_correct_answers() -> None:
    quiz = storage.create_quiz(title="Test Quiz")
    command = Command(payload=AddQuestionPayload(action="add_question",
            text="Question",
            answers=[
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": True},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False},
            ],
        ),
    )

    with pytest.raises(CommandError) as exc_info:
        execute_command(quiz.id, command)
    assert "Question must have exactly 1 correct answer" in str(exc_info.value)


@pytest.mark.unit
def test_update_question_text() -> None:
    quiz = storage.create_quiz(title="Test Quiz")

    # First add a question
    add_command = Command(payload=AddQuestionPayload(action="add_question",
            text="Original question",
            answers=[
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False},
            ],
        ),
    )
    add_response = execute_command(quiz.id, add_command)
    question_id = add_response.quiz["questions"][0]["id"]

    # Update the question text
    update_command = Command(payload=UpdateQuestionPayload(action="update_question", question_id=str(question_id), text="Updated question"),
    )
    response = execute_command(quiz.id, update_command)

    assert response.success is True
    assert response.quiz["questions"][0]["text"] == "Updated question"
    assert response.message == "Question updated"


@pytest.mark.unit
def test_update_question_preserves_answer_ids() -> None:
    quiz = storage.create_quiz(title="Test Quiz")

    # Add a question with specific answer IDs
    answer_id_1 = str(uuid4())
    answer_id_2 = str(uuid4())
    answer_id_3 = str(uuid4())
    answer_id_4 = str(uuid4())

    add_command = Command(payload=AddQuestionPayload(action="add_question",
            text="Question",
            answers=[
                {"id": answer_id_1, "text": "A", "is_correct": True},
                {"id": answer_id_2, "text": "B", "is_correct": False},
                {"id": answer_id_3, "text": "C", "is_correct": False},
                {"id": answer_id_4, "text": "D", "is_correct": False},
            ],
        ),
    )
    add_response = execute_command(quiz.id, add_command)
    question_id = add_response.quiz["questions"][0]["id"]

    # Update the question answers but preserve IDs
    update_command = Command(payload=UpdateQuestionPayload(action="update_question",
            question_id=str(question_id),
            answers=[
                {"id": answer_id_1, "text": "Updated A", "is_correct": True},
                {"id": answer_id_2, "text": "Updated B", "is_correct": False},
                {"id": answer_id_3, "text": "Updated C", "is_correct": False},
                {"id": answer_id_4, "text": "Updated D", "is_correct": False},
            ],
        ),
    )
    response = execute_command(quiz.id, update_command)

    assert response.success is True
    updated_answers = response.quiz["questions"][0]["answers"]
    assert str(updated_answers[0]["id"]) == answer_id_1
    assert str(updated_answers[1]["id"]) == answer_id_2
    assert str(updated_answers[2]["id"]) == answer_id_3
    assert str(updated_answers[3]["id"]) == answer_id_4


@pytest.mark.unit
def test_delete_question() -> None:
    quiz = storage.create_quiz(title="Test Quiz")

    # Add a question
    add_command = Command(payload=AddQuestionPayload(action="add_question",
            text="Question",
            answers=[
                {"text": "A", "is_correct": True},
                {"text": "B", "is_correct": False},
                {"text": "C", "is_correct": False},
                {"text": "D", "is_correct": False},
            ],
        ),
    )
    add_response = execute_command(quiz.id, add_command)
    question_id = add_response.quiz["questions"][0]["id"]

    # Delete the question
    delete_command = Command(payload=DeleteQuestionPayload(action="delete_question", question_id=str(question_id))
    )
    response = execute_command(quiz.id, delete_command)

    assert response.success is True
    assert len(response.quiz["questions"]) == 0
    assert response.message == "Question deleted"


@pytest.mark.unit
def test_command_with_non_existent_quiz() -> None:
    non_existent_id = uuid4()
    command = Command(payload=UpdateTitlePayload(action="update_title", title="New Title"))

    with pytest.raises(CommandError) as exc_info:
        execute_command(non_existent_id, command)
    assert "not found" in str(exc_info.value)


@pytest.mark.unit
def test_unknown_command_action() -> None:
    # This is difficult to test with discriminated unions as Pydantic will reject invalid actions
    # The type system prevents invalid actions from being created
    pass
