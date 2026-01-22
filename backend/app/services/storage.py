from datetime import datetime, timezone
from uuid import UUID

from app.models.audit import AuditLogEntry, QuizSnapshot
from app.models.chat import ChatMessage
from app.models.quiz import Quiz, QuizSummary


class InMemoryStorage:
    def __init__(self) -> None:
        self._quizzes: dict[UUID, Quiz] = {}
        self._audit_log: dict[UUID, list[AuditLogEntry]] = {}
        self._chat_history: dict[UUID, list[ChatMessage]] = {}

    def create_quiz(self, title: str) -> Quiz:
        quiz = Quiz(title=title)
        self._quizzes[quiz.id] = quiz
        return quiz

    def get_quiz(self, quiz_id: UUID) -> Quiz | None:
        return self._quizzes.get(quiz_id)

    def list_quizzes(self) -> list[QuizSummary]:
        return [
            QuizSummary(
                id=q.id,
                title=q.title,
                created_at=q.created_at,
                question_count=len(q.questions),
            )
            for q in self._quizzes.values()
        ]

    def update_quiz(self, quiz: Quiz) -> Quiz:
        quiz.updated_at = datetime.now(timezone.utc)
        self._quizzes[quiz.id] = quiz
        return quiz

    def delete_quiz(self, quiz_id: UUID) -> bool:
        if quiz_id in self._quizzes:
            del self._quizzes[quiz_id]
            return True
        return False

    def add_audit_entry(self, entry: AuditLogEntry) -> None:
        """Add an audit log entry for a quiz."""
        if entry.quiz_id not in self._audit_log:
            self._audit_log[entry.quiz_id] = []
        self._audit_log[entry.quiz_id].append(entry)

    def get_audit_log(self, quiz_id: UUID, limit: int = 50) -> list[AuditLogEntry]:
        """Get audit log for a quiz, most recent first."""
        entries = self._audit_log.get(quiz_id, [])
        # Return most recent first
        return list(reversed(entries[-limit:]))

    def get_audit_entry(self, quiz_id: UUID, event_id: UUID) -> AuditLogEntry | None:
        """Get a specific audit entry by event ID."""
        entries = self._audit_log.get(quiz_id, [])
        for entry in entries:
            if entry.event_id == event_id:
                return entry
        return None

    def restore_snapshot(self, quiz_id: UUID, snapshot: QuizSnapshot) -> Quiz:
        quiz = Quiz(
            id=snapshot.id,
            title=snapshot.title,
            created_at=snapshot.created_at,
            updated_at=snapshot.updated_at,
            questions=snapshot.questions,
        )
        self._quizzes[quiz_id] = quiz
        return quiz

    def add_chat_message(self, message: ChatMessage) -> None:
        if message.quiz_id not in self._chat_history:
            self._chat_history[message.quiz_id] = []
        self._chat_history[message.quiz_id].append(message)

    def get_chat_history(self, quiz_id: UUID, limit: int = 50) -> list[ChatMessage]:
        messages = self._chat_history.get(quiz_id, [])
        return messages[-limit:]

    def get_chat_message_count(self, quiz_id: UUID) -> int:
        return len(self._chat_history.get(quiz_id, []))


storage = InMemoryStorage()
