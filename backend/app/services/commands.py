from uuid import UUID, uuid4

from app.models.audit import AuditLogEntry, QuizSnapshot
from app.models.quiz import Quiz, Question, Answer
from app.models.command import (
    Command,
    CommandResponse,
    UpdateTitlePayload,
    AddQuestionPayload,
    UpdateQuestionPayload,
    DeleteQuestionPayload,
)
from app.services.storage import storage


class CommandError(Exception):
    pass


def execute_command(quiz_id: UUID, command: Command, user_type: str = "manual") -> CommandResponse:
    quiz = storage.get_quiz(quiz_id)
    if not quiz:
        raise CommandError(f"Quiz {quiz_id} not found")

    snapshot_before = QuizSnapshot(**quiz.model_dump())

    payload = command.payload

    if isinstance(payload, UpdateTitlePayload):
        quiz.title = payload.title
        message = "Title updated"

    elif isinstance(payload, AddQuestionPayload):
        answers = [Answer(**a) for a in payload.answers]

        if len(answers) != 4:
            raise CommandError("Question must have exactly 4 answers")
        correct_count = sum(1 for a in answers if a.is_correct)
        if correct_count != 1:
            raise CommandError("Question must have exactly 1 correct answer")

        question = Question(
            text=payload.text, answers=answers, explanation=payload.explanation
        )
        quiz.questions.append(question)
        message = "Question added"

    elif isinstance(payload, UpdateQuestionPayload):
        q_id = UUID(payload.question_id)
        for q in quiz.questions:
            if q.id == q_id:
                if payload.text is not None:
                    q.text = payload.text
                if payload.explanation is not None:
                    q.explanation = payload.explanation
                if payload.answers is not None:
                    answers = [Answer(**a) for a in payload.answers]

                    if len(answers) != 4:
                        raise CommandError("Question must have exactly 4 answers")
                    correct_count = sum(1 for a in answers if a.is_correct)
                    if correct_count != 1:
                        raise CommandError("Question must have exactly 1 correct answer")
                    q.answers = answers
                break
        else:
            raise CommandError(f"Question {q_id} not found")
        message = "Question updated"

    elif isinstance(payload, DeleteQuestionPayload):
        q_id = UUID(payload.question_id)
        quiz.questions = [q for q in quiz.questions if q.id != q_id]
        message = "Question deleted"

    else:
        raise CommandError(f"Unknown action: {payload.action}")

    updated_quiz = storage.update_quiz(quiz)
    event_id = uuid4()

    snapshot_after = QuizSnapshot(**updated_quiz.model_dump())

    audit_entry = AuditLogEntry(
        event_id=event_id,
        quiz_id=quiz_id,
        timestamp=snapshot_after.updated_at,
        action=payload.action,
        user_type=user_type,
        payload=payload.model_dump(),
        snapshot_before=snapshot_before,
        snapshot_after=snapshot_after,
        message=message,
    )
    storage.add_audit_entry(audit_entry)

    return CommandResponse(
        success=True,
        quiz=updated_quiz.model_dump(),
        event_id=event_id,
        message=message,
    )
