from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, String, text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .ticket import Ticket
    from .user import User


class AssignmentHistory(Base):
    __tablename__ = "assignment_history"
    __table_args__ = (
        Index(
            "ix_assignment_history_ticket_timestamp",
            "ticket_id",
            "timestamp",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    ticket_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("tickets.id", ondelete="CASCADE"),
        nullable=False,
    )
    previous_assignee_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    new_assignee_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    assignment_reason: Mapped[str] = mapped_column(String(500), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP"),
    )

    ticket: Mapped[Ticket] = relationship(
        "Ticket",
        back_populates="assignment_entries",
    )
    previous_assignee: Mapped[User | None] = relationship(
        "User",
        back_populates="previous_assignment_entries",
        foreign_keys=[previous_assignee_id],
    )
    new_assignee: Mapped[User | None] = relationship(
        "User",
        back_populates="new_assignment_entries",
        foreign_keys=[new_assignee_id],
    )
