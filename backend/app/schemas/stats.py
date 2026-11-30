"""Pydantic schemas for role-scoped RTI dashboard summary statistics."""

from pydantic import BaseModel


class StatsSummaryResponse(BaseModel):
    """Aggregated application status and overdue counts scoped to the current user."""

    total: int
    submitted: int
    assigned: int
    under_review: int
    info_requested: int
    approved: int
    rejected: int
    closed: int
    overdue: int
