"""Centralized application status transition, app_no formatting, and SLA service.

All application status changes MUST go through `record_status_change` so an
immutable audit row is always written to `status_history`.
"""

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.application import Application, ApplicationStatus
from app.models.status_history import StatusHistory

TERMINAL_STATUSES = {
    ApplicationStatus.CLOSED,
    ApplicationStatus.REJECTED,
}


def format_app_no(year: int, sequence_number: int) -> str:
    """Format a canonical unique RTI application number like 'RTI-2026-000123'."""
    return f"RTI-{year}-{sequence_number:06d}"


def calculate_due_date(filed_on: datetime) -> datetime:
    """Compute statutory RTI response deadline from filing timestamp."""
    settings = get_settings()
    return filed_on + timedelta(days=settings.RTI_DEFAULT_DUE_DAYS)


def record_status_change(
    db: Session,
    application: Application,
    to_status: ApplicationStatus,
    changed_by_id: int,
    remarks: str | None = None,
    *,
    is_initial: bool = False,
) -> StatusHistory:
    """Transition an application's status and append a `status_history` record.

    Args:
        db: Active SQLAlchemy session.
        application: Target RTI application instance.
        to_status: New ApplicationStatus value.
        changed_by_id: ID of the user performing the change.
        remarks: Optional audit comment explaining the change.
        is_initial: Set True on initial filing so `from_status` is stored as None.

    Returns:
        The flushed StatusHistory ORM record.
    """
    previous_status: str | None = None if is_initial else application.status.value
    application.status = to_status

    if to_status in TERMINAL_STATUSES:
        application.closed_at = datetime.now(timezone.utc)
    elif application.closed_at is not None and to_status == ApplicationStatus.APPEALED:
        application.closed_at = None

    history_entry = StatusHistory(
        application_id=application.id,
        from_status=previous_status,
        to_status=to_status.value,
        changed_by_id=changed_by_id,
        remarks=remarks,
    )
    db.add(history_entry)
    db.flush()
    return history_entry
