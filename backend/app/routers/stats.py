"""Role-aware SLA and status summary statistics router."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.application import Application, ApplicationStatus
from app.models.user import User
from app.schemas.stats import StatsSummaryResponse
from app.services.application_service import apply_role_scope
from app.services.status_service import SLA_RESOLVED_STATUSES

router = APIRouter(prefix="/stats", tags=["Stats"])


@router.get("/summary", response_model=StatsSummaryResponse)
def get_stats_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> StatsSummaryResponse:
    """Return role-scoped RTI counts by status and overdue count."""
    scoped_subquery = apply_role_scope(select(Application), current_user).subquery()
    now = datetime.now(timezone.utc)

    row = db.execute(
        select(
            func.count(scoped_subquery.c.id).label("total"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.SUBMITTED, 1), else_=0)
            ).label("submitted"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.ASSIGNED, 1), else_=0)
            ).label("assigned"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.UNDER_REVIEW, 1), else_=0)
            ).label("under_review"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.INFO_REQUESTED, 1), else_=0)
            ).label("info_requested"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.APPROVED, 1), else_=0)
            ).label("approved"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.REJECTED, 1), else_=0)
            ).label("rejected"),
            func.sum(
                case((scoped_subquery.c.status == ApplicationStatus.CLOSED, 1), else_=0)
            ).label("closed"),
            func.sum(
                case(
                    (
                        (scoped_subquery.c.due_date < now)
                        & scoped_subquery.c.status.notin_(SLA_RESOLVED_STATUSES),
                        1,
                    ),
                    else_=0,
                )
            ).label("overdue"),
        )
    ).one()

    return StatsSummaryResponse(
        total=int(row.total or 0),
        submitted=int(row.submitted or 0),
        assigned=int(row.assigned or 0),
        under_review=int(row.under_review or 0),
        info_requested=int(row.info_requested or 0),
        approved=int(row.approved or 0),
        rejected=int(row.rejected or 0),
        closed=int(row.closed or 0),
        overdue=int(row.overdue or 0),
    )
