"""Pydantic schemas for status history audit entries."""

from datetime import datetime

from app.schemas.common import ORMBaseSchema


class StatusHistoryRead(ORMBaseSchema):
    """Immutable audit record of a single status transition."""

    id: int
    application_id: int
    from_status: str | None
    to_status: str
    changed_by_id: int
    changed_by_name: str | None = None
    changed_by_role: str | None = None
    remarks: str | None
    created_at: datetime
