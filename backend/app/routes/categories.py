"""Development-only task category endpoints.

These endpoints have no authentication and must not be exposed publicly.
"""

from collections.abc import Iterator
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from ..database.connection import SessionLocal
from ..models.task_category import TaskCategory
from ..schemas.task_category import (
    TaskCategoryCreate,
    TaskCategoryRead,
)


router = APIRouter(
    prefix="/api/categories",
    tags=["Development - Task Categories"],
)


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post(
    "",
    response_model=TaskCategoryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    payload: TaskCategoryCreate,
    db: Session = Depends(get_db),
) -> TaskCategory:
    existing = db.scalar(
        select(TaskCategory).where(TaskCategory.name == payload.name)
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists",
        )

    category = TaskCategory(
        name=payload.name,
        complexity_points=payload.complexity_points,
        is_active=payload.is_active,
    )
    db.add(category)
    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A category with this name already exists",
        )
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create category",
        )
    return category


@router.get("", response_model=list[TaskCategoryRead])
def list_categories(
    active_only: bool = Query(
        default=False,
        description="Return only active task categories",
    ),
    db: Session = Depends(get_db),
) -> list[TaskCategory]:
    statement = select(TaskCategory)
    if active_only:
        statement = statement.where(TaskCategory.is_active.is_(True))
    statement = statement.order_by(TaskCategory.name.asc())

    try:
        return list(db.scalars(statement).all())
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve categories",
        )


@router.get("/{category_id}", response_model=TaskCategoryRead)
def get_category(
    category_id: UUID,
    db: Session = Depends(get_db),
) -> TaskCategory:
    try:
        category = db.scalar(
            select(TaskCategory).where(TaskCategory.id == category_id)
        )
    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve category",
        )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return category
