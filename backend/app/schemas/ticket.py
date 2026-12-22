from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


TicketStatus = Literal["New", "Assigned", "In Progress", "Completed"]
ReviewStatus = Literal["Not Required", "Pending Review", "Reviewed"]
NewTicketStatus = Literal["New"]
CreationReviewStatus = Literal["Not Required", "Pending Review"]
Subject = Annotated[str, Field(min_length=1, max_length=500)]
ExternalId = Annotated[str, Field(min_length=1, max_length=255)]
PositivePoints = Annotated[int, Field(gt=0)]


def validate_timezone_aware(value: datetime | None) -> datetime | None:
    if value is not None and (value.tzinfo is None or value.utcoffset() is None):
        raise ValueError("timestamp must be timezone-aware")
    return value


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    external_request_id: ExternalId | None = None
    source_email_id: ExternalId | None = None
    email_subject: Subject
    description: str | None = None
    category_id: UUID | None = None
    status: NewTicketStatus = "New"
    review_status: CreationReviewStatus | None = None

    @model_validator(mode="after")
    def set_review_status_for_unknown_category(self) -> "TicketCreate":
        if self.category_id is None:
            self.review_status = "Pending Review"
        elif self.review_status is None:
            self.review_status = "Not Required"
        return self


class TicketUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    external_request_id: ExternalId | None = None
    source_email_id: ExternalId | None = None
    email_subject: Subject | None = None
    description: str | None = None
    category_id: UUID | None = None
    status: TicketStatus | None = None
    review_status: ReviewStatus | None = None


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    external_request_id: ExternalId | None
    source_email_id: ExternalId | None
    email_subject: Subject
    description: str | None
    category_id: UUID | None
    assigned_user_id: UUID | None
    status: TicketStatus
    review_status: ReviewStatus
    complexity_points_snapshot: PositivePoints | None
    created_at: datetime
    assigned_at: datetime | None
    started_at: datetime | None
    completed_at: datetime | None

    _validate_created_at = field_validator("created_at")(validate_timezone_aware)
    _validate_assigned_at = field_validator("assigned_at")(validate_timezone_aware)
    _validate_started_at = field_validator("started_at")(validate_timezone_aware)
    _validate_completed_at = field_validator("completed_at")(validate_timezone_aware)
