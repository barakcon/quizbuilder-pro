from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class UpdateTitlePayload(BaseModel):
    action: Literal["update_title"] = "update_title"
    title: str


class AddQuestionPayload(BaseModel):
    action: Literal["add_question"] = "add_question"
    text: str
    answers: list[dict[str, Any]]
    explanation: str | None = None


class UpdateQuestionPayload(BaseModel):
    action: Literal["update_question"] = "update_question"
    question_id: str
    text: str | None = None
    answers: list[dict[str, Any]] | None = None
    explanation: str | None = None


class DeleteQuestionPayload(BaseModel):
    action: Literal["delete_question"] = "delete_question"
    question_id: str


class Command(BaseModel):
    payload: (
        UpdateTitlePayload
        | AddQuestionPayload
        | UpdateQuestionPayload
        | DeleteQuestionPayload
    ) = Field(discriminator="action")


class CommandResponse(BaseModel):
    success: bool
    quiz: dict[str, Any]
    event_id: UUID
    message: str | None = None
