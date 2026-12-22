from __future__ import annotations

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


AssignmentReason = Annotated[str, Field(min_length=1, max_length=500)]


def validate_timezone_aware(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return value


class AssignmentHistoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ticket_id: UUID
    previous_assignee_id: UUID | None = None
    new_assignee_id: UUID | None = None
    assignment_reason: AssignmentReason


class AssignmentHistoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    previous_assignee_id: UUID | None = None
    new_assignee_id: UUID | None = None
    assignment_reason: AssignmentReason | None = None


class AssignmentHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    ticket_id: UUID
    previous_assignee_id: UUID | None
    new_assignee_id: UUID | None
    assignment_reason: AssignmentReason
    timestamp: datetime

    _validate_timestamp = field_validator("timestamp")(validate_timezone_aware)
