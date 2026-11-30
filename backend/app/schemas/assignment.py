"""Pydantic schemas for officer assignments."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMBaseSchema


class AssignmentCreate(BaseModel):
    """Payload to assign an officer (PIO) to an RTI application."""

    officer_id: int
    notes: str | None = None


class AssignmentRead(ORMBaseSchema):
    """Serialized officer assignment record."""

    id: int
    application_id: int
    officer_id: int
    assigned_by_id: int | None
    notes: str | None
    is_active: bool
    assigned_at: datetime
    unassigned_at: datetime | None
