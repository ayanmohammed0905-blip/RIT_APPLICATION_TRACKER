"""Public departments router for RTI filing dropdowns."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.department import Department
from app.schemas.department import DepartmentSummary

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.get("", response_model=list[DepartmentSummary])
def list_departments(db: Session = Depends(get_db)) -> list[Department]:
    """Return all active departments (public endpoint)."""
    stmt = (
        select(Department)
        .where(Department.is_active.is_(True))
        .order_by(Department.name.asc())
    )
    return list(db.scalars(stmt).all())
