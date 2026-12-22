"""Development-only ticket endpoints."""

from collections.abc import Iterator
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from ..database.connection import SessionLocal
from ..models.task_category import TaskCategory
from ..models.ticket import Ticket
from ..models.ticket_history import TicketHistory
from ..models.assignment_history import AssignmentHistory
from ..schemas.assignment_history import AssignmentHistoryRead
from ..schemas.ticket import (
    ReviewStatus,
    TicketCreate,
    TicketRead,
    TicketStatus,
)
from ..schemas.ticket_history import TicketHistoryRead


router = APIRouter(
    prefix="/api/tickets",
    tags=["Development - Tickets"],
)


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post(
    "",
    response_model=TicketRead,
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
) -> Ticket:
    try:
        if payload.external_request_id is not None:
            existing = db.scalar(
                select(Ticket).where(
                    Ticket.external_request_id == payload.external_request_id
                )
            )
            if existing is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A ticket with this external request ID already exists",
                )

        if payload.source_email_id is not None:
            existing = db.scalar(
                select(Ticket).where(
                    Ticket.source_email_id == payload.source_email_id
                )
            )
            if existing is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A ticket with this source email ID already exists",
                )

        category = None
        if payload.category_id is not None:
            category = db.scalar(
                select(TaskCategory).where(
                    TaskCategory.id == payload.category_id
                )
            )
            if category is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Category not found",
                )
            if not category.is_active:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Category is inactive",
                )
    except HTTPException:
        raise
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create ticket",
        ) from None

    if category is None:
        review_status = "Pending Review"
        complexity_points_snapshot = None
        category_id = None
    else:
        review_status = "Not Required"
        complexity_points_snapshot = category.complexity_points
        category_id = category.id

    ticket = Ticket(
        external_request_id=payload.external_request_id,
        source_email_id=payload.source_email_id,
        email_subject=payload.email_subject,
        description=payload.description,
        category_id=category_id,
        assigned_user_id=None,
        status="New",
        review_status=review_status,
        complexity_points_snapshot=complexity_points_snapshot,
    )
    db.add(ticket)
    try:
        db.commit()
        db.refresh(ticket)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A ticket with a duplicate external or source identifier already exists",
        ) from None
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create ticket",
        ) from None
    return ticket


@router.get("", response_model=list[TicketRead])
def list_tickets(
    ticket_status: TicketStatus | None = Query(
        default=None,
        alias="status",
        description="Filter by ticket status",
    ),
    review_status: ReviewStatus | None = Query(
        default=None,
        description="Filter by review status",
    ),
    db: Session = Depends(get_db),
) -> list[Ticket]:
    statement = select(Ticket)
    if ticket_status is not None:
        statement = statement.where(Ticket.status == ticket_status)
    if review_status is not None:
        statement = statement.where(Ticket.review_status == review_status)
    statement = statement.order_by(Ticket.created_at.desc())

    try:
        return list(db.scalars(statement).all())
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve tickets",
        ) from None


@router.get("/{ticket_id}/history", response_model=list[TicketHistoryRead])
def get_ticket_history(
    ticket_id: UUID,
    db: Session = Depends(get_db),
) -> list[TicketHistory]:
    try:
        ticket = db.scalar(select(Ticket).where(Ticket.id == ticket_id))
        if ticket is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found",
            )

        statement = (
            select(TicketHistory)
            .where(TicketHistory.ticket_id == ticket_id)
            .order_by(TicketHistory.timestamp.asc(), TicketHistory.id.asc())
        )
        return list(db.scalars(statement).all())
    except HTTPException:
        raise
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve ticket history",
        ) from None


@router.get("/{ticket_id}/assignments", response_model=list[AssignmentHistoryRead])
def get_ticket_assignments(
    ticket_id: UUID,
    db: Session = Depends(get_db),
) -> list[AssignmentHistory]:
    try:
        ticket = db.scalar(select(Ticket).where(Ticket.id == ticket_id))
        if ticket is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found",
            )

        statement = (
            select(AssignmentHistory)
            .where(AssignmentHistory.ticket_id == ticket_id)
            .order_by(AssignmentHistory.timestamp.asc(), AssignmentHistory.id.asc())
        )
        return list(db.scalars(statement).all())
    except HTTPException:
        raise
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve ticket assignment history",
        ) from None


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket_id: UUID,
    db: Session = Depends(get_db),
) -> Ticket:
    try:
        ticket = db.scalar(select(Ticket).where(Ticket.id == ticket_id))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve ticket",
        ) from None

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )
    return ticket
