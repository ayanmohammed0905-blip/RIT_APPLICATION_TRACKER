"""RTI Applications workflow router: filing, listing, details, assignment, and status updates."""

from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.application import Application, ApplicationStatus
from app.models.assignment import Assignment
from app.models.department import Department
from app.models.user import User, UserRole
from app.schemas.application import (
    ApplicationAssignRequest,
    ApplicationCreate,
    ApplicationDetailRead,
    ApplicationListResponse,
    ApplicationRead,
    ApplicationStatusUpdate,
)
from app.services.application_service import (
    apply_role_scope,
    ensure_application_access,
    get_application_or_404,
    serialize_application,
    serialize_application_detail,
)
from app.services.email_service import (
    send_application_submitted_email,
    send_officer_assigned_email,
    send_status_updated_email,
)
from app.services.status_service import (
    SLA_RESOLVED_STATUSES,
    calculate_due_date,
    generate_reference_number,
    record_status_change,
    validate_status_transition,
)

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post(
    "",
    response_model=ApplicationRead,
    status_code=status.HTTP_201_CREATED,
)
def submit_application(
    payload: ApplicationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.CITIZEN)),
) -> ApplicationRead:
    """Citizen-only endpoint to file a new RTI application."""
    department = db.get(Department, payload.department_id)
    if department is None or not department.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        )

    filed_on = datetime.now(timezone.utc)
    app_no = generate_reference_number(db, filed_on)
    due_date = calculate_due_date(filed_on, is_urgent=payload.is_urgent)

    application = Application(
        app_no=app_no,
        citizen_id=current_user.id,
        department_id=department.id,
        subject=payload.title.strip(),
        description=payload.description.strip(),
        applicant_address=payload.applicant_address.strip() if payload.applicant_address else None,
        is_bpl=payload.is_bpl,
        is_urgent=payload.is_urgent,
        status=ApplicationStatus.SUBMITTED,
        filed_on=filed_on,
        due_date=due_date,
    )
    db.add(application)
    db.flush()

    record_status_change(
        db,
        application,
        ApplicationStatus.SUBMITTED,
        changed_by_id=current_user.id,
        remarks="Application submitted by citizen.",
        is_initial=True,
    )
    db.commit()
    db.refresh(application)

    background_tasks.add_task(
        send_application_submitted_email,
        to_email=current_user.email,
        citizen_name=current_user.full_name,
        reference_number=application.app_no,
        department_name=department.name,
        due_date=application.due_date,
    )
    return serialize_application(application)


@router.get("", response_model=ApplicationListResponse)
def list_applications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: ApplicationStatus | None = Query(default=None, alias="status"),
    department_id: int | None = Query(default=None),
    search: str | None = Query(default=None, max_length=100),
    overdue_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplicationListResponse:
    """List RTI applications with role-based scoping, pagination, and filters."""
    stmt = apply_role_scope(select(Application), current_user)

    if status_filter is not None:
        stmt = stmt.where(Application.status == status_filter)
    if department_id is not None:
        stmt = stmt.where(Application.department_id == department_id)
    if search:
        term = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Application.app_no.ilike(term),
                Application.subject.ilike(term),
            )
        )
    if overdue_only:
        now = datetime.now(timezone.utc)
        stmt = stmt.where(
            Application.due_date < now,
            Application.status.notin_(SLA_RESOLVED_STATUSES),
        )

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = list(
        db.scalars(
            stmt.order_by(Application.filed_on.desc(), Application.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )

    return ApplicationListResponse(
        total=int(total),
        skip=skip,
        limit=limit,
        items=[serialize_application(app) for app in rows],
    )


@router.get("/{application_id}", response_model=ApplicationDetailRead)
def get_application_detail(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ApplicationDetailRead:
    """Return full RTI application details, department, officer, attachments, and timeline."""
    application = get_application_or_404(db, application_id, with_details=True)
    ensure_application_access(application, current_user)
    return serialize_application_detail(application)


@router.patch("/{application_id}/assign", response_model=ApplicationDetailRead)
def assign_application(
    application_id: int,
    payload: ApplicationAssignRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
) -> ApplicationDetailRead:
    """Admin-only endpoint to assign an RTI application to a PIO officer."""
    application = get_application_or_404(db, application_id, with_details=True)

    if application.status in {ApplicationStatus.CLOSED, ApplicationStatus.REJECTED}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot assign an application in terminal status '{application.status.value}'",
        )

    officer = db.get(User, payload.officer_id)
    if officer is None or not officer.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Officer not found",
        )
    if officer.role != UserRole.OFFICER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target user must have the 'officer' role",
        )
    if officer.department_id != application.department_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Officer does not belong to the application's department",
        )

    # Mark any prior active assignment inactive before recording the new assignment.
    now = datetime.now(timezone.utc)
    for existing_assignment in application.assignments:
        if existing_assignment.is_active:
            existing_assignment.is_active = False
            existing_assignment.unassigned_at = now

    assignment = Assignment(
        application_id=application.id,
        officer_id=officer.id,
        assigned_by_id=current_user.id,
        notes=payload.remarks,
        is_active=True,
        assigned_at=now,
    )
    db.add(assignment)
    application.assigned_officer_id = officer.id

    target_status = (
        ApplicationStatus.ASSIGNED
        if application.status == ApplicationStatus.SUBMITTED
        else application.status
    )
    remarks = payload.remarks or f"Assigned to officer {officer.full_name}."
    record_status_change(
        db,
        application,
        target_status,
        changed_by_id=current_user.id,
        remarks=remarks,
    )
    citizen = application.citizen
    db.commit()
    db.expire_all()

    application = get_application_or_404(db, application_id, with_details=True)

    background_tasks.add_task(
        send_officer_assigned_email,
        to_email=citizen.email,
        citizen_name=citizen.full_name,
        reference_number=application.app_no,
        officer_name=officer.full_name,
    )
    return serialize_application_detail(application)


@router.patch("/{application_id}/status", response_model=ApplicationDetailRead)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.OFFICER, UserRole.ADMIN)),
) -> ApplicationDetailRead:
    """Officer or admin endpoint to transition an application's status with mandatory remarks."""
    application = get_application_or_404(db, application_id, with_details=True)
    ensure_application_access(application, current_user)

    try:
        validate_status_transition(application.status, payload.status)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    record_status_change(
        db,
        application,
        payload.status,
        changed_by_id=current_user.id,
        remarks=payload.remarks,
    )
    citizen = application.citizen
    db.commit()
    db.expire_all()

    application = get_application_or_404(db, application_id, with_details=True)

    background_tasks.add_task(
        send_status_updated_email,
        to_email=citizen.email,
        citizen_name=citizen.full_name,
        reference_number=application.app_no,
        new_status=application.status.value,
        remarks=payload.remarks,
    )
    return serialize_application_detail(application)
