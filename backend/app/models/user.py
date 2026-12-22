from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Boolean, CheckConstraint, DateTime, Index, String, text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .assignment_history import AssignmentHistory
    from .ticket_history import TicketHistory
    from .ticket import Ticket


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "role IN ('Admin', 'Teammate')",
            name="ck_users_role",
        ),
        CheckConstraint(
            "availability IN ('Available', 'Unavailable')",
            name="ck_users_availability",
        ),
        Index("ix_users_availability_active", "availability", "is_active"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    availability: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    last_assigned_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP"),
    )

    assigned_tickets: Mapped[list[Ticket]] = relationship(
        "Ticket",
        back_populates="assigned_user",
        foreign_keys="Ticket.assigned_user_id",
    )
    ticket_history_entries: Mapped[list[TicketHistory]] = relationship(
        "TicketHistory",
        back_populates="changed_by_user",
        foreign_keys="TicketHistory.changed_by",
    )
    previous_assignment_entries: Mapped[list[AssignmentHistory]] = relationship(
        "AssignmentHistory",
        back_populates="previous_assignee",
        foreign_keys="AssignmentHistory.previous_assignee_id",
    )
    new_assignment_entries: Mapped[list[AssignmentHistory]] = relationship(
        "AssignmentHistory",
        back_populates="new_assignee",
        foreign_keys="AssignmentHistory.new_assignee_id",
    )
