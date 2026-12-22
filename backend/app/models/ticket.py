from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .assignment_history import AssignmentHistory
    from .task_category import TaskCategory
    from .ticket_history import TicketHistory
    from .user import User


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint(
            "status IN ('New', 'Assigned', 'In Progress', 'Completed')",
            name="ck_tickets_status",
        ),
        CheckConstraint(
            "complexity_points_snapshot IS NULL OR complexity_points_snapshot > 0",
            name="ck_tickets_complexity_snapshot_positive",
        ),
        CheckConstraint(
            "review_status IN ('Not Required', 'Pending Review', 'Reviewed')",
            name="ck_tickets_review_status",
        ),
        Index("ix_tickets_status_assigned_user", "status", "assigned_user_id"),
        Index("ix_tickets_category_status", "category_id", "status"),
        Index(
            "ix_tickets_assignment_queue",
            "status",
            "category_id",
            "assigned_user_id",
            postgresql_where=text(
                "status = 'New' "
                "AND category_id IS NOT NULL "
                "AND assigned_user_id IS NULL "
                "AND review_status != 'Pending Review'"
            ),
        ),
        Index(
            "ix_tickets_active_assignee",
            "assigned_user_id",
            postgresql_where=text("status != 'Completed'"),
        ),
        Index(
            "ix_tickets_unassigned_status",
            "status",
            postgresql_where=text("assigned_user_id IS NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    external_request_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    source_email_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    email_subject: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("task_categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    assigned_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="New",
        server_default="New",
    )
    review_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Not Required",
        server_default=text("'Not Required'"),
    )
    complexity_points_snapshot: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP"),
    )
    assigned_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    category: Mapped[TaskCategory | None] = relationship(
        "TaskCategory",
        back_populates="tickets",
    )
    assigned_user: Mapped[User | None] = relationship(
        "User",
        back_populates="assigned_tickets",
        foreign_keys=[assigned_user_id],
    )
    history_entries: Mapped[list[TicketHistory]] = relationship(
        "TicketHistory",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )
    assignment_entries: Mapped[list[AssignmentHistory]] = relationship(
        "AssignmentHistory",
        back_populates="ticket",
        cascade="all, delete-orphan",
    )
