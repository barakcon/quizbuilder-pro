import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import app
from app.services.storage import storage


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_storage() -> None:
    storage._quizzes.clear()
    storage._audit_log.clear()
    storage._chat_history.clear()


@pytest.mark.integration
@patch("app.api.chat.bedrock_provider")
def test_generate_quiz(mock_provider: AsyncMock) -> None:
    mock_provider.model = "test-model"
    mock_provider.generate_quiz = AsyncMock(
        return_value={
            "title": "Python Basics",
            "questions": [
                {
                    "text": "What is Python?",
                    "explanation": "Python is a programming language",
                    "answers": [
                        {"text": "A language", "is_correct": True},
                        {"text": "A snake", "is_correct": False},
                        {"text": "A tool", "is_correct": False},
                        {"text": "A framework", "is_correct": False},
                    ],
                }
            ],
            "tokens_used": 500,
            "cost_usd": 0.008,
        }
    )

    response = client.post("/api/chat/generate", json={"prompt": "Create a Python quiz"})

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["quiz"]["title"] == "Python Basics"
    assert len(data["quiz"]["questions"]) == 1
    assert data["tokens_used"] == 500
    assert data["cost_usd"] == 0.008


@pytest.mark.integration
@patch("app.api.chat.bedrock_provider")
def test_chat_with_quiz(mock_provider: AsyncMock) -> None:
    mock_provider.model = "test-model"
    quiz_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = quiz_response.json()["id"]

    client.post(
        f"/api/quizzes/{quiz_id}/cmd",
        json={
            "payload": {
                "action": "add_question",
                "text": "Original question?",
                "answers": [
                    {"text": "A", "is_correct": True},
                    {"text": "B", "is_correct": False},
                    {"text": "C", "is_correct": False},
                    {"text": "D", "is_correct": False},
                ],
            }
        },
    )

    quiz = client.get(f"/api/quizzes/{quiz_id}").json()
    question_id = quiz["questions"][0]["id"]

    mock_provider.edit_quiz = AsyncMock(
        return_value={
            "message": "I updated question 1",
            "commands": [
                {
                    "action": "update_question",
                    "question_id": question_id,
                    "text": "Updated question?",
                }
            ],
            "tokens_used": 600,
            "cost_usd": 0.009,
        }
    )

    response = client.post(
        f"/api/quizzes/{quiz_id}/chat", json={"message": "Update the first question"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["message"] == "I updated question 1"
    assert data["quiz"]["questions"][0]["text"] == "Updated question?"
    assert data["tokens_used"] == 600

    history_response = client.get(f"/api/quizzes/{quiz_id}/history")
    events = history_response.json()["events"]
    ai_events = [e for e in events if e["user_type"] == "ai"]
    assert len(ai_events) == 1


@pytest.mark.integration
@patch("app.api.chat.bedrock_provider")
def test_chat_with_invalid_command(mock_provider: AsyncMock) -> None:
    mock_provider.model = "test-model"
    quiz_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = quiz_response.json()["id"]

    mock_provider.edit_quiz = AsyncMock(
        return_value={
            "message": "I tried to update",
            "commands": [
                {
                    "action": "update_question",
                    "question_id": "00000000-0000-0000-0000-000000000000",
                    "text": "New text",
                }
            ],
            "tokens_used": 500,
            "cost_usd": 0.008,
        }
    )

    response = client.post(
        f"/api/quizzes/{quiz_id}/chat", json={"message": "Update question 99"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "error"
    assert len(data["errors"]) > 0
    assert data["quiz"] is None


@pytest.mark.integration
def test_get_chat_history() -> None:
    quiz_response = client.post("/api/quizzes", json={"title": "Test Quiz"})
    quiz_id = quiz_response.json()["id"]

    response = client.get(f"/api/quizzes/{quiz_id}/chat/history")

    assert response.status_code == 200
    data = response.json()
    assert data["quiz_id"] == quiz_id
    assert data["messages"] == []
    assert data["total_prompts"] == 0


@pytest.mark.integration
def test_get_usage_stats() -> None:
    response = client.get("/api/usage/stats")

    assert response.status_code == 200
    data = response.json()
    assert "total_prompts" in data
    assert "total_tokens" in data
    assert "total_cost_usd" in data
