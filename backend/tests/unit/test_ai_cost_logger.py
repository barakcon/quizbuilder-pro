import pytest
from pathlib import Path
from uuid import uuid4
from app.ai.cost_logger import CostLogger


@pytest.fixture
def temp_log_file(tmp_path: Path) -> Path:
    return tmp_path / "test_ai_costs.jsonl"


@pytest.fixture
def logger(temp_log_file: Path) -> CostLogger:
    return CostLogger(str(temp_log_file))


def test_log_request_creates_file(logger: CostLogger, temp_log_file: Path) -> None:
    logger.log_request(
        model="test-model",
        tokens_input=100,
        tokens_output=200,
        cost_usd=0.005,
        user_message="Test message",
    )

    assert temp_log_file.exists()
    content = temp_log_file.read_text()
    assert "test-model" in content
    assert "Test message" in content


def test_log_request_with_quiz_id(logger: CostLogger) -> None:
    quiz_id = uuid4()
    logger.log_request(
        model="test-model",
        tokens_input=100,
        tokens_output=200,
        cost_usd=0.005,
        user_message="Test",
        quiz_id=quiz_id,
    )


def test_get_total_usage_empty(logger: CostLogger) -> None:
    stats = logger.get_total_usage()
    assert stats["total_prompts"] == 0
    assert stats["total_tokens"] == 0
    assert stats["total_cost_usd"] == 0.0


def test_get_total_usage_with_logs(logger: CostLogger) -> None:
    logger.log_request(
        model="test-model",
        tokens_input=100,
        tokens_output=200,
        cost_usd=0.005,
        user_message="Test 1",
    )
    logger.log_request(
        model="test-model",
        tokens_input=150,
        tokens_output=250,
        cost_usd=0.007,
        user_message="Test 2",
    )

    stats = logger.get_total_usage()
    assert stats["total_prompts"] == 2
    assert stats["total_tokens"] == 700
    assert stats["total_cost_usd"] == 0.012
