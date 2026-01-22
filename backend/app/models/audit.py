"""Audit logging models for time travel functionality."""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class QuizSnapshot(BaseModel):
    """Immutable point-in-time quiz state."""

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    questions: list[dict[str, Any]]


class AuditLogEntry(BaseModel):
    """Single command execution record."""

    event_id: UUID
    quiz_id: UUID
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    action: str  # "update_title", "add_question", etc.
    user_type: str = "manual"  # Future: "ai"
    payload: dict[str, Any]
    snapshot_before: QuizSnapshot
    snapshot_after: QuizSnapshot
    message: str | None = None


class AuditLogResponse(BaseModel):
    """Response containing audit log history."""

    quiz_id: UUID
    total_events: int
    events: list[AuditLogEntry]


class RollbackRequest(BaseModel):
    """Request to rollback quiz to a specific event."""

    event_id: UUID


class RollbackResponse(BaseModel):
    """Response from rollback operation."""

    success: bool
    quiz: dict[str, Any]
    rolled_back_to: UUID
    message: str
