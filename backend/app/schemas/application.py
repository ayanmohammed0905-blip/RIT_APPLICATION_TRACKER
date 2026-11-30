"""Pydantic schemas for RTI applications, assignments, and status transitions."""

from datetime import datetime

from pydantic import AliasChoices, BaseModel, EmailStr, Field, field_validator

from app.models.application import ApplicationStatus
from app.schemas.appeal import AppealRead
from app.schemas.assignment import AssignmentRead
from app.schemas.attachment import AttachmentRead
from app.schemas.common import ORMBaseSchema
from app.schemas.department import DepartmentSummary
from app.schemas.reply import ReplyRead
from app.schemas.status_history import StatusHistoryRead


class OfficerSummary(ORMBaseSchema):
    """Minimal assigned officer details exposed inside application views."""

    id: int
    name: str = Field(..., validation_alias=AliasChoices("name", "full_name"))
    email: EmailStr
    department_id: int | None


class ApplicationCreate(BaseModel):
    """Payload for a citizen to submit a new RTI application."""

    title: str = Field(
        ...,
        min_length=5,
        max_length=255,
        validation_alias=AliasChoices("title", "subject"),
    )
    description: str = Field(..., min_length=10)
    department_id: int
    applicant_address: str | None = Field(default=None, max_length=1000)
    is_bpl: bool = False
    is_urgent: bool = False


class ApplicationUpdate(BaseModel):
    """Payload for updating editable application fields."""

    department_id: int | None = None
    assigned_officer_id: int | None = None
    title: str | None = Field(
        default=None,
        min_length=5,
        max_length=255,
        validation_alias=AliasChoices("title", "subject"),
    )
    description: str | None = Field(default=None, min_length=10)
    applicant_address: str | None = Field(default=None, max_length=1000)
    is_bpl: bool | None = None


class ApplicationAssignRequest(BaseModel):
    """Admin-only payload to assign an RTI application to an officer."""

    officer_id: int
    remarks: str | None = Field(default=None, max_length=1000)


class ApplicationStatusUpdate(BaseModel):
    """Officer/admin payload to transition application status with mandatory remarks."""

    status: ApplicationStatus
    remarks: str = Field(
        ...,
        min_length=1,
        validation_alias=AliasChoices("remarks", "response_text"),
    )

    @field_validator("remarks")
    @classmethod
    def remarks_must_not_be_blank(cls, value: str) -> str:
        """Ensure remarks/response_text is not just whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Remarks must not be empty")
        return cleaned


class ApplicationRead(ORMBaseSchema):
    """Summary representation of an RTI application including SLA metrics."""

    id: int
    reference_number: str
    citizen_id: int
    department_id: int
    assigned_officer_id: int | None
    title: str
    description: str
    applicant_address: str | None
    is_bpl: bool
    is_urgent: bool
    status: ApplicationStatus
    filed_on: datetime
    due_date: datetime
    closed_at: datetime | None
    is_overdue: bool
    days_remaining: int
    created_at: datetime
    updated_at: datetime


class ApplicationListResponse(BaseModel):
    """Paginated RTI application listing."""

    total: int
    skip: int
    limit: int
    items: list[ApplicationRead]


class ApplicationDetailRead(ApplicationRead):
    """Detailed RTI application view with department, officer, attachments, and timeline."""

    department: DepartmentSummary
    assigned_officer: OfficerSummary | None = None
    assignments: list[AssignmentRead] = []
    attachments: list[AttachmentRead] = []
    replies: list[ReplyRead] = []
    appeals: list[AppealRead] = []
    status_history: list[StatusHistoryRead] = []
