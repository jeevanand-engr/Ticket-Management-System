from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


TicketStatus = Literal["New", "Assigned", "In Progress", "Completed"]
Remarks = str | None


def validate_timezone_aware(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return value


class TicketHistoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ticket_id: UUID
    previous_status: TicketStatus | None = None
    new_status: TicketStatus
    changed_by: UUID | None = None
    remarks: Remarks = None


class TicketHistoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    previous_status: TicketStatus | None = None
    new_status: TicketStatus | None = None
    changed_by: UUID | None = None
    remarks: Remarks = None


class TicketHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    ticket_id: UUID
    previous_status: TicketStatus | None
    new_status: TicketStatus
    changed_by: UUID | None
    timestamp: datetime
    remarks: Remarks

    _validate_timestamp = field_validator("timestamp")(validate_timezone_aware)
