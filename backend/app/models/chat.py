"""Chat models for AI conversation."""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single chat message in a conversation."""

    id: UUID = Field(default_factory=uuid4)
    quiz_id: UUID
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tokens_used: int | None = None


class ChatRequest(BaseModel):
    """Request to chat with AI about a quiz."""

    message: str = Field(min_length=1, max_length=2000)


class GenerateQuizRequest(BaseModel):
    """Request to generate a new quiz from a prompt."""

    prompt: str = Field(min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    """Response from AI chat interaction."""

    message: str  # AI response message
    quiz: dict[str, Any] | None  # Updated quiz (None if all commands failed)
    tokens_used: int
    cost_usd: float
    status: str  # "success" | "partial" | "error"
    errors: list[str] = Field(default_factory=list)


class GenerateQuizResponse(BaseModel):
    """Response from quiz generation."""

    quiz: dict[str, Any]
    tokens_used: int
    cost_usd: float
    status: str  # "success" | "error"
    errors: list[str] = Field(default_factory=list)


class ChatHistoryResponse(BaseModel):
    """Response containing chat history for a quiz."""

    quiz_id: UUID
    messages: list[ChatMessage]
    total_prompts: int
