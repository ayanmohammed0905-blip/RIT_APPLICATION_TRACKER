"""Shared query scoping, access-control, and serialization helpers for RTI applications."""

from fastapi import HTTPException, status
from sqlalchemy import Select, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.application import Application
from app.models.status_history import StatusHistory
from app.models.user import User, UserRole
from app.schemas.application import (
    ApplicationDetailRead,
    ApplicationRead,
    OfficerSummary,
)
from app.schemas.attachment import AttachmentRead
from app.schemas.department import DepartmentSummary
from app.schemas.status_history import StatusHistoryRead
from app.services.status_service import compute_sla_metrics


def apply_role_scope(stmt: Select[tuple[Application]], current_user: User) -> Select[tuple[Application]]:
    """Restrict an Application SELECT query according to the caller's role."""
    if current_user.role == UserRole.ADMIN:
        return stmt

    if current_user.role == UserRole.CITIZEN:
        return stmt.where(Application.citizen_id == current_user.id)

    # Officer (PIO): sees applications assigned to them or unassigned within their department.
    if current_user.department_id is not None:
        return stmt.where(
            or_(
                Application.assigned_officer_id == current_user.id,
                (
                    (Application.department_id == current_user.department_id)
                    & (Application.assigned_officer_id.is_(None))
                ),
            )
        )
    return stmt.where(Application.assigned_officer_id == current_user.id)


def ensure_application_access(application: Application, current_user: User) -> None:
    """Verify the current user is permitted to access the given application."""
    if current_user.role == UserRole.ADMIN:
        return

    if current_user.role == UserRole.CITIZEN:
        if application.citizen_id == current_user.id:
            return
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this application",
        )

    if current_user.role == UserRole.OFFICER:
        is_assigned = application.assigned_officer_id == current_user.id
        is_same_dept = (
            current_user.department_id is not None
            and application.department_id == current_user.department_id
        )
        if is_assigned or is_same_dept:
            return
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this department's application",
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Insufficient permissions",
    )


def get_application_or_404(
    db: Session,
    application_id: int,
    *,
    with_details: bool = False,
) -> Application:
    """Fetch an Application by primary key or raise 404 Not Found."""
    if not with_details:
        application = db.get(Application, application_id)
    else:
        application = (
            db.query(Application)
            .options(
                joinedload(Application.citizen),
                joinedload(Application.department),
                joinedload(Application.assigned_officer),
                selectinload(Application.assignments),
                selectinload(Application.attachments),
                selectinload(Application.replies),
                selectinload(Application.appeals),
                selectinload(Application.status_history).joinedload(StatusHistory.changed_by),
            )
            .filter(Application.id == application_id)
            .first()
        )

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return application


def serialize_application(application: Application) -> ApplicationRead:
    """Convert an Application ORM object to ApplicationRead with SLA metrics."""
    is_overdue, days_remaining = compute_sla_metrics(application.due_date, application.status)
    return ApplicationRead(
        id=application.id,
        reference_number=application.app_no,
        citizen_id=application.citizen_id,
        department_id=application.department_id,
        assigned_officer_id=application.assigned_officer_id,
        title=application.subject,
        description=application.description,
        applicant_address=application.applicant_address,
        is_bpl=application.is_bpl,
        is_urgent=application.is_urgent,
        status=application.status,
        filed_on=application.filed_on,
        due_date=application.due_date,
        closed_at=application.closed_at,
        is_overdue=is_overdue,
        days_remaining=days_remaining,
        created_at=application.created_at,
        updated_at=application.updated_at,
    )


def serialize_application_detail(application: Application) -> ApplicationDetailRead:
    """Convert an Application ORM object with eager-loaded relations to ApplicationDetailRead."""
    base = serialize_application(application)
    timeline = [
        StatusHistoryRead(
            id=entry.id,
            application_id=entry.application_id,
            from_status=entry.from_status,
            to_status=entry.to_status,
            changed_by_id=entry.changed_by_id,
            changed_by_name=entry.changed_by.full_name if entry.changed_by else None,
            changed_by_role=entry.changed_by.role.value if entry.changed_by else None,
            remarks=entry.remarks,
            created_at=entry.created_at,
        )
        for entry in sorted(application.status_history, key=lambda item: (item.created_at, item.id))
    ]

    return ApplicationDetailRead(
        **base.model_dump(),
        department=DepartmentSummary.model_validate(application.department),
        assigned_officer=(
            OfficerSummary.model_validate(application.assigned_officer)
            if application.assigned_officer is not None
            else None
        ),
        assignments=application.assignments,
        attachments=[AttachmentRead.model_validate(att) for att in application.attachments],
        replies=application.replies,
        appeals=application.appeals,
        status_history=timeline,
    )
