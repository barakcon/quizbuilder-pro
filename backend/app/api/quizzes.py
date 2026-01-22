import logging
from fastapi import APIRouter, HTTPException, status
from uuid import UUID, uuid4

from app.models.audit import (
    AuditLogEntry,
    AuditLogResponse,
    QuizSnapshot,
    RollbackRequest,
    RollbackResponse,
)
from app.models.quiz import Quiz, QuizSummary, CreateQuizRequest, QuizImportData, Question, Answer
from app.models.command import Command, CommandResponse
from app.services.storage import storage
from app.services.commands import execute_command, CommandError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/quizzes", tags=["Quizzes"])


@router.post("", response_model=Quiz, status_code=status.HTTP_201_CREATED)
async def create_quiz(request: CreateQuizRequest) -> Quiz:
    return storage.create_quiz(title=request.title)


@router.get("", response_model=dict)
async def list_quizzes() -> dict[str, list[QuizSummary]]:
    return {"quizzes": storage.list_quizzes()}


@router.get("/{quiz_id}", response_model=Quiz)
async def get_quiz(quiz_id: UUID) -> Quiz:
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found"
        )
    return quiz


@router.post("/{quiz_id}/cmd", response_model=CommandResponse)
async def execute_quiz_command(quiz_id: UUID, command: Command) -> CommandResponse:
    try:
        return execute_command(quiz_id, command)
    except CommandError as e:
        logger.error("Command failed: %s", str(e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{quiz_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_quiz(quiz_id: UUID) -> None:
    if not storage.delete_quiz(quiz_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found"
        )


@router.get("/{quiz_id}/export")
async def export_quiz(quiz_id: UUID) -> dict:
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found"
        )

    return {
        "version": "1.0",
        "title": quiz.title,
        "questions": [
            {
                "text": q.text,
                "explanation": q.explanation,
                "answers": [
                    {"text": a.text, "is_correct": a.is_correct} for a in q.answers
                ],
            }
            for q in quiz.questions
        ],
    }


@router.get("/{quiz_id}/history", response_model=AuditLogResponse)
async def get_quiz_history(quiz_id: UUID, limit: int = 50) -> AuditLogResponse:
    """Get audit log history for a quiz."""
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found"
        )

    events = storage.get_audit_log(quiz_id, limit=limit)
    return AuditLogResponse(
        quiz_id=quiz_id,
        total_events=len(events),
        events=events,
    )


@router.get("/{quiz_id}/history/{event_id}", response_model=AuditLogEntry)
async def get_audit_entry(quiz_id: UUID, event_id: UUID) -> AuditLogEntry:
    """Get a specific audit entry by event ID."""
    entry = storage.get_audit_entry(quiz_id, event_id)
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Audit entry not found"
        )
    return entry


@router.post("/{quiz_id}/rollback", response_model=RollbackResponse)
async def rollback_quiz(quiz_id: UUID, request: RollbackRequest) -> RollbackResponse:
    """Rollback quiz to a previous state."""
    entry = storage.get_audit_entry(quiz_id, request.event_id)
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Audit entry not found"
        )

    # Capture state BEFORE rollback
    current_quiz = storage.get_quiz(quiz_id)
    if not current_quiz:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found"
        )
    snapshot_before_rollback = QuizSnapshot(**current_quiz.model_dump())

    # Restore snapshot_before (the state at that point)
    restored_quiz = storage.restore_snapshot(quiz_id, entry.snapshot_before)
    snapshot_after_rollback = QuizSnapshot(**restored_quiz.model_dump())

    # Log the rollback action
    rollback_entry = AuditLogEntry(
        event_id=uuid4(),
        quiz_id=quiz_id,
        action="rollback",
        user_type="manual",
        payload={"target_event_id": str(request.event_id)},
        snapshot_before=snapshot_before_rollback,
        snapshot_after=snapshot_after_rollback,
        message=f"Rolled back to event {request.event_id}",
    )
    storage.add_audit_entry(rollback_entry)
    logger.info("✓ Rolled back quiz to event %s", request.event_id)

    return RollbackResponse(
        success=True,
        quiz=restored_quiz.model_dump(),
        rolled_back_to=request.event_id,
        message="Quiz rolled back successfully",
    )


@router.post("/import", response_model=Quiz, status_code=status.HTTP_201_CREATED)
async def import_quiz(data: QuizImportData) -> Quiz:
    # Basic validation
    if not data.title or not data.questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid quiz data"
        )

    # Create quiz
    quiz = storage.create_quiz(title=data.title)

    # Add questions
    for q_data in data.questions:
        answers = [Answer(**a) for a in q_data["answers"]]

        # Validate 4 answers, 1 correct
        if len(answers) != 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each question must have exactly 4 answers",
            )
        correct_count = sum(1 for a in answers if a.is_correct)
        if correct_count != 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each question must have exactly 1 correct answer",
            )

        question = Question(
            text=q_data["text"],
            explanation=q_data.get("explanation"),
            answers=answers,
        )
        quiz.questions.append(question)

    storage.update_quiz(quiz)
    logger.info("✓ Imported quiz '%s' with %d questions", data.title, len(quiz.questions))
    return quiz
