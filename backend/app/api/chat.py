import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.ai.bedrock import bedrock_provider
from app.ai.cost_logger import cost_logger
from app.models.chat import (
    ChatHistoryResponse,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    GenerateQuizRequest,
    GenerateQuizResponse,
)
from app.models.command import Command
from app.models.quiz import Quiz
from app.services.commands import CommandError, execute_command
from app.services.storage import storage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat/generate")
async def generate_quiz(request: GenerateQuizRequest) -> GenerateQuizResponse:
    logger.info("Generating quiz: %s", request.prompt[:80])
    try:
        result = await bedrock_provider.generate_quiz(request.prompt)

        quiz = storage.create_quiz(title=result["title"])

        for question_data in result["questions"]:
            command_payload = {
                "action": "add_question",
                "text": question_data["text"],
                "explanation": question_data.get("explanation"),
                "answers": question_data["answers"],
            }
            try:
                execute_command(quiz.id, Command(payload=command_payload), user_type="ai")
            except CommandError as e:
                logger.warning("Failed to add question: %s", str(e))

        cost_logger.log_request(
            model=bedrock_provider.model,
            tokens_input=result["tokens_used"] // 2,
            tokens_output=result["tokens_used"] // 2,
            cost_usd=result["cost_usd"],
            user_message=request.prompt,
            quiz_id=quiz.id,
        )

        refreshed_quiz = storage.get_quiz(quiz.id)
        if not refreshed_quiz:
            logger.error("Quiz creation failed for quiz_id: %s", quiz.id)
            raise HTTPException(status_code=500, detail="Quiz creation failed")

        logger.info("✓ Generated quiz '%s' with %d questions", result["title"], len(refreshed_quiz.questions))
        return GenerateQuizResponse(
            quiz=refreshed_quiz.model_dump(),
            tokens_used=result["tokens_used"],
            cost_usd=result["cost_usd"],
            status="success",
        )

    except Exception as e:
        logger.error("Quiz generation failed: %s", str(e))
        cost_logger.log_request(
            model=bedrock_provider.model,
            tokens_input=0,
            tokens_output=0,
            cost_usd=0.0,
            user_message=request.prompt,
            error=str(e),
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/quizzes/{quiz_id}/chat")
async def chat_with_quiz(quiz_id: UUID, request: ChatRequest) -> ChatResponse:
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    user_message = ChatMessage(
        quiz_id=quiz_id,
        role="user",
        content=request.message,
    )
    storage.add_chat_message(user_message)

    try:
        chat_history = storage.get_chat_history(quiz_id, limit=10)
        result = await bedrock_provider.edit_quiz(quiz, request.message, chat_history)

        errors: list[str] = []
        successful_commands = 0

        for cmd_data in result["commands"]:
            try:
                execute_command(quiz_id, Command(payload=cmd_data), user_type="ai")
                successful_commands += 1
            except (CommandError, ValueError) as e:
                error_msg = f"Command '{cmd_data.get('action', 'unknown')}' failed: {str(e)}"
                errors.append(error_msg)

        if successful_commands == len(result["commands"]) and not errors:
            status = "success"
        elif successful_commands > 0:
            status = "partial"
            logger.warning("Partial command success: %d/%d", successful_commands, len(result["commands"]))
        else:
            status = "error"
            logger.error("All commands failed for quiz %s", quiz_id)

        cost_logger.log_request(
            model=bedrock_provider.model,
            tokens_input=result["tokens_used"] // 2,
            tokens_output=result["tokens_used"] // 2,
            cost_usd=result["cost_usd"],
            user_message=request.message,
            quiz_id=quiz_id,
        )

        assistant_message = ChatMessage(
            quiz_id=quiz_id,
            role="assistant",
            content=result["message"],
            tokens_used=result["tokens_used"],
        )
        storage.add_chat_message(assistant_message)

        updated_quiz = storage.get_quiz(quiz_id)

        return ChatResponse(
            message=result["message"],
            quiz=updated_quiz.model_dump() if updated_quiz and successful_commands > 0 else None,
            tokens_used=result["tokens_used"],
            cost_usd=result["cost_usd"],
            status=status,
            errors=errors,
        )

    except Exception as e:
        logger.error("Chat error: %s", str(e))
        cost_logger.log_request(
            model=bedrock_provider.model,
            tokens_input=0,
            tokens_output=0,
            cost_usd=0.0,
            user_message=request.message,
            quiz_id=quiz_id,
            error=str(e),
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quizzes/{quiz_id}/chat/history")
async def get_chat_history(quiz_id: UUID, limit: int = 50) -> ChatHistoryResponse:
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    messages = storage.get_chat_history(quiz_id, limit=limit)
    total_prompts = storage.get_chat_message_count(quiz_id) // 2

    return ChatHistoryResponse(
        quiz_id=quiz_id,
        messages=messages,
        total_prompts=total_prompts,
    )


@router.get("/usage/stats")
async def get_usage_stats() -> dict[str, Any]:
    return cost_logger.get_total_usage()
