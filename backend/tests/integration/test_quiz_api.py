import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.storage import storage


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage() -> None:
    storage._quizzes.clear()


@pytest.mark.integration
def test_create_quiz(client: TestClient) -> None:
    response = client.post("/api/quizzes", json={"title": "Test Quiz"})

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Quiz"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.integration
def test_list_quizzes(client: TestClient) -> None:
    # Create two quizzes
    client.post("/api/quizzes", json={"title": "Quiz 1"})
    client.post("/api/quizzes", json={"title": "Quiz 2"})

    response = client.get("/api/quizzes")

    assert response.status_code == 200
    data = response.json()
    assert "quizzes" in data
    assert len(data["quizzes"]) == 2


@pytest.mark.integration
def test_get_quiz(client: TestClient) -> None:
    create_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = create_response.json()["id"]

    response = client.get(f"/api/quizzes/{quiz_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == quiz_id
    assert data["title"] == "Test Quiz"


@pytest.mark.integration
def test_get_quiz_not_found(client: TestClient) -> None:
    from uuid import uuid4

    response = client.get(f"/api/quizzes/{uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Quiz not found"


@pytest.mark.integration
def test_execute_command_update_title(client: TestClient) -> None:
    create_response = client.post("/api/quizzes", json={"title": "Original Title"})
    quiz_id = create_response.json()["id"]

    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={"payload": {"action": "update_title", "title": "New Title"}},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["quiz"]["title"] == "New Title"
    assert data["message"] == "Title updated"


@pytest.mark.integration
def test_execute_command_add_question(client: TestClient) -> None:
    create_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = create_response.json()["id"]

    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "What is the capital of France?",
                "answers": [
                    {"text": "Paris", "is_correct": True},
                    {"text": "London", "is_correct": False},
                    {"text": "Berlin", "is_correct": False},
                    {"text": "Madrid", "is_correct": False},
                ],
            }
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["quiz"]["questions"]) == 1
    assert data["quiz"]["questions"][0]["text"] == "What is the capital of France?"


@pytest.mark.integration
def test_execute_command_rejects_invalid_question(client: TestClient) -> None:
    create_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = create_response.json()["id"]

    # Try to add question with only 3 answers
    response = client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Question",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                ],
            }
        },
    )

    assert response.status_code == 400
    assert "Question must have exactly 4 answers" in response.json()["detail"]


@pytest.mark.integration
def test_delete_quiz(client: TestClient) -> None:
    create_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = create_response.json()["id"]

    response = client.delete(f"/api/quizzes/{quiz_id}")

    assert response.status_code == 204

    # Verify quiz is deleted
    get_response = client.get(f"/api/quizzes/{quiz_id}")
    assert get_response.status_code == 404


@pytest.mark.integration
def test_delete_quiz_not_found(client: TestClient) -> None:
    from uuid import uuid4

    response = client.delete(f"/api/quizzes/{uuid4()}")

    assert response.status_code == 404


@pytest.mark.integration
def test_export_quiz(client: TestClient) -> None:
    # Create quiz with questions
    create_response = client.post("/api/quizzes", json={"title": "Geography Quiz"})
    quiz_id = create_response.json()["id"]

    # Add a question
    client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "What is the capital of France?",
                "answers": [
                    {"text": "Paris", "is_correct": True},
                    {"text": "London", "is_correct": False},
                    {"text": "Berlin", "is_correct": False},
                    {"text": "Madrid", "is_correct": False},
                ],
            }
        },
    )

    # Export the quiz
    response = client.get(f"/api/quizzes/{quiz_id}/export")

    assert response.status_code == 200
    data = response.json()
    assert data["version"] == "1.0"
    assert data["title"] == "Geography Quiz"
    assert len(data["questions"]) == 1
    assert data["questions"][0]["text"] == "What is the capital of France?"
    assert len(data["questions"][0]["answers"]) == 4


@pytest.mark.integration
def test_export_quiz_not_found(client: TestClient) -> None:
    from uuid import uuid4

    response = client.get(f"/api/quizzes/{uuid4()}/export")

    assert response.status_code == 404


@pytest.mark.integration
def test_import_quiz(client: TestClient) -> None:
    quiz_data = {
        "version": "1.0",
        "title": "Imported Quiz",
        "questions": [
            {
                "text": "What is 2+2?",
                "explanation": "Basic math",
                "answers": [
                    {"text": "4", "is_correct": True},
                    {"text": "3", "is_correct": False},
                    {"text": "5", "is_correct": False},
                    {"text": "6", "is_correct": False},
                ],
            }
        ],
    }

    response = client.post("/api/quizzes/import", json=quiz_data)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Imported Quiz"
    assert len(data["questions"]) == 1
    assert data["questions"][0]["text"] == "What is 2+2?"
    assert data["questions"][0]["explanation"] == "Basic math"


@pytest.mark.integration
def test_import_quiz_rejects_invalid_answers_count(client: TestClient) -> None:
    quiz_data = {
        "version": "1.0",
        "title": "Invalid Quiz",
        "questions": [
            {
                "text": "Question",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                ],
            }
        ],
    }

    response = client.post("/api/quizzes/import", json=quiz_data)

    assert response.status_code == 400
    assert "exactly 4 answers" in response.json()["detail"]


@pytest.mark.integration
def test_import_quiz_rejects_multiple_correct_answers(client: TestClient) -> None:
    quiz_data = {
        "version": "1.0",
        "title": "Invalid Quiz",
        "questions": [
            {
                "text": "Question",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": True},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        ],
    }

    response = client.post("/api/quizzes/import", json=quiz_data)

    assert response.status_code == 400
    assert "exactly 1 correct answer" in response.json()["detail"]


@pytest.mark.integration
def test_export_import_roundtrip(client: TestClient) -> None:
    # Create quiz with questions
    create_response = client.post("/api/quizzes", json={"title": "Original Quiz"})
    quiz_id = create_response.json()["id"]

    # Add a question
    client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Test question",
                "explanation": "Test explanation",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        },
    )

    # Export
    export_response = client.get(f"/api/quizzes/{quiz_id}/export")
    export_data = export_response.json()

    # Import
    import_response = client.post("/api/quizzes/import", json=export_data)
    import_data = import_response.json()

    # Verify roundtrip
    assert import_data["title"] == "Original Quiz"
    assert len(import_data["questions"]) == 1
    assert import_data["questions"][0]["text"] == "Test question"
    assert import_data["questions"][0]["explanation"] == "Test explanation"
