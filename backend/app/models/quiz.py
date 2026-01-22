from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class Answer(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    text: str = Field(min_length=1, max_length=200)
    is_correct: bool

    @field_validator("text")
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Answer text cannot be empty or whitespace only")
        return stripped


class Question(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    text: str = Field(min_length=1, max_length=500)
    explanation: str | None = Field(None, max_length=1000)
    answers: list[Answer] = Field(min_length=4, max_length=4)

    @field_validator("text")
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Question text cannot be empty or whitespace only")
        return stripped


class Quiz(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str = Field(min_length=1, max_length=200)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    questions: list[Question] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def validate_title_not_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Quiz title cannot be empty or whitespace only")
        return stripped


class QuizSummary(BaseModel):
    id: UUID
    title: str
    created_at: datetime
    question_count: int


class CreateQuizRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class QuizImportData(BaseModel):
    version: str
    title: str
    questions: list[dict]
