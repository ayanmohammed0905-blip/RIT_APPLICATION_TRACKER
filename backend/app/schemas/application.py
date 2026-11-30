"""Pydantic schemas for RTI applications."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.application import ApplicationStatus
from app.schemas.appeal import AppealRead
from app.schemas.assignment import AssignmentRead
from app.schemas.common import ORMBaseSchema
from app.schemas.reply import ReplyRead
from app.schemas.status_history import StatusHistoryRead


class ApplicationCreate(BaseModel):
    """Payload for a citizen to submit a new RTI application."""

    department_id: int
    subject: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=10)


class ApplicationUpdate(BaseModel):
    """Payload for updating editable application fields."""

    department_id: int | None = None
    assigned_officer_id: int | None = None
    subject: str | None = Field(default=None, min_length=5, max_length=255)
    description: str | None = Field(default=None, min_length=10)


class ApplicationStatusUpdate(BaseModel):
    """Payload to transition an application's status (always logged to status_history)."""

    status: ApplicationStatus
    remarks: str | None = None


class ApplicationRead(ORMBaseSchema):
    """Summary representation of an RTI application."""

    id: int
    app_no: str
    citizen_id: int
    department_id: int
    assigned_officer_id: int | None
    subject: str
    description: str
    status: ApplicationStatus
    filed_on: datetime
    due_date: datetime
    closed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ApplicationDetailRead(ApplicationRead):
    """Detailed RTI application view including assignments, replies, appeals, and audit history."""

    assignments: list[AssignmentRead] = []
    replies: list[ReplyRead] = []
    appeals: list[AppealRead] = []
    status_history: list[StatusHistoryRead] = []
