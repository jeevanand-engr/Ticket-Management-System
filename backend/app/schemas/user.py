from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


Name = Annotated[str, Field(min_length=1, max_length=255)]
EmailAddress = Annotated[
    str,
    Field(
        min_length=3,
        max_length=320,
        pattern=r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$",
    ),
]
Role = Literal["Admin", "Teammate"]
Availability = Literal["Available", "Unavailable"]


def validate_timezone_aware(value: datetime | None) -> datetime | None:
    if value is not None and (value.tzinfo is None or value.utcoffset() is None):
        raise ValueError("timestamp must be timezone-aware")
    return value


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name
    email: EmailAddress
    role: Role
    availability: Availability = "Available"
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name | None = None
    email: EmailAddress | None = None
    role: Role | None = None
    availability: Availability | None = None
    is_active: bool | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: Name
    email: EmailAddress
    role: Role
    availability: Availability
    is_active: bool
    last_assigned_at: datetime | None
    created_at: datetime

    _validate_created_at = field_validator("created_at")(validate_timezone_aware)
    _validate_last_assigned_at = field_validator("last_assigned_at")(
        validate_timezone_aware
    )
