"""Centralized application status transition, reference numbering, and SLA service.

All application status changes MUST go through `record_status_change` so an
immutable audit row is always written to `status_history`.
"""

import math
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.application import Application, ApplicationStatus
from app.models.status_history import StatusHistory

TERMINAL_STATUSES = {
    ApplicationStatus.CLOSED,
    ApplicationStatus.REJECTED,
}

# Statuses considered resolved for SLA overdue calculation.
SLA_RESOLVED_STATUSES = {
    ApplicationStatus.APPROVED,
    ApplicationStatus.REJECTED,
    ApplicationStatus.CLOSED,
}

# Explicit state machine enforcing valid workflow transitions.
VALID_TRANSITIONS: dict[ApplicationStatus, set[ApplicationStatus]] = {
    ApplicationStatus.SUBMITTED: {
        ApplicationStatus.ASSIGNED,
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.TRANSFERRED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.ASSIGNED: {
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.IN_PROGRESS,
        ApplicationStatus.INFO_REQUESTED,
        ApplicationStatus.REPLIED,
        ApplicationStatus.APPROVED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.TRANSFERRED,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.UNDER_REVIEW: {
        ApplicationStatus.IN_PROGRESS,
        ApplicationStatus.INFO_REQUESTED,
        ApplicationStatus.REPLIED,
        ApplicationStatus.APPROVED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.TRANSFERRED,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.INFO_REQUESTED: {
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.IN_PROGRESS,
        ApplicationStatus.REPLIED,
        ApplicationStatus.APPROVED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.IN_PROGRESS: {
        ApplicationStatus.INFO_REQUESTED,
        ApplicationStatus.REPLIED,
        ApplicationStatus.APPROVED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.TRANSFERRED,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.REPLIED: {
        ApplicationStatus.APPROVED,
        ApplicationStatus.CLOSED,
        ApplicationStatus.APPEALED,
    },
    ApplicationStatus.APPROVED: {
        ApplicationStatus.CLOSED,
        ApplicationStatus.APPEALED,
    },
    ApplicationStatus.TRANSFERRED: {
        ApplicationStatus.ASSIGNED,
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.APPEALED: {
        ApplicationStatus.UNDER_REVIEW,
        ApplicationStatus.REPLIED,
        ApplicationStatus.APPROVED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.CLOSED,
    },
    ApplicationStatus.REJECTED: set(),
    ApplicationStatus.CLOSED: set(),
}


def ensure_utc(dt: datetime) -> datetime:
    """Attach UTC tzinfo when a datetime comes back naive (e.g. from SQLite)."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def generate_reference_number(db: Session, filed_on: datetime) -> str:
    """Generate a unique sequential RTI reference number like 'RTI-2026-00001'."""
    year = ensure_utc(filed_on).year
    prefix = f"RTI-{year}-"
    existing_count = db.scalar(
        select(func.count(Application.id)).where(Application.app_no.like(f"{prefix}%"))
    ) or 0
    seq = int(existing_count) + 1

    while True:
        candidate = f"{prefix}{seq:05d}"
        exists = db.scalar(select(Application.id).where(Application.app_no == candidate))
        if exists is None:
            return candidate
        seq += 1


def calculate_due_date(filed_on: datetime, *, is_urgent: bool = False) -> datetime:
    """Compute statutory RTI response deadline (48h for urgent/life-and-liberty, else 30 days)."""
    settings = get_settings()
    base = ensure_utc(filed_on)
    if is_urgent:
        return base + timedelta(hours=settings.RTI_LIFE_LIBERTY_HOURS)
    return base + timedelta(days=settings.RTI_DEFAULT_DUE_DAYS)


def compute_sla_metrics(
    due_date: datetime,
    status: ApplicationStatus,
    now: datetime | None = None,
) -> tuple[bool, int]:
    """Return `(is_overdue, days_remaining)` for an application."""
    current_time = ensure_utc(now) if now is not None else datetime.now(timezone.utc)
    due_utc = ensure_utc(due_date)
    seconds_delta = (due_utc - current_time).total_seconds()

    if seconds_delta >= 0:
        days_remaining = math.ceil(seconds_delta / 86400)
    else:
        days_remaining = math.floor(seconds_delta / 86400)

    is_overdue = (status not in SLA_RESOLVED_STATUSES) and (current_time > due_utc)
    return is_overdue, days_remaining


def validate_status_transition(
    current_status: ApplicationStatus,
    target_status: ApplicationStatus,
) -> None:
    """Validate whether transitioning from `current_status` to `target_status` is permitted."""
    if current_status in TERMINAL_STATUSES:
        raise ValueError(
            f"Cannot modify an application in terminal status '{current_status.value}'"
        )
    if current_status == target_status:
        raise ValueError(f"Application is already in status '{target_status.value}'")

    allowed = VALID_TRANSITIONS.get(current_status, set())
    if target_status not in allowed:
        raise ValueError(
            f"Invalid status transition from '{current_status.value}' to '{target_status.value}'"
        )


def record_status_change(
    db: Session,
    application: Application,
    to_status: ApplicationStatus,
    changed_by_id: int,
    remarks: str | None = None,
    *,
    is_initial: bool = False,
) -> StatusHistory:
    """Transition an application's status and append a `status_history` record."""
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
