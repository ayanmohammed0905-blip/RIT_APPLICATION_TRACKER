"""Pydantic schemas for RTI appeals."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.appeal import AppealLevel, AppealStatus
from app.schemas.common import ORMBaseSchema


class AppealCreate(BaseModel):
    """Payload for a citizen to file an appeal on an RTI application."""

    appeal_level: AppealLevel = AppealLevel.FIRST_APPEAL
    grounds: str = Field(..., min_length=10)


class AppealDecisionUpdate(BaseModel):
    """Payload for an appellate authority / admin to update an appeal decision."""

    status: AppealStatus
    decision_notes: str | None = None


class AppealRead(ORMBaseSchema):
    """Serialized appeal record."""

    id: int
    application_id: int
    appellant_id: int
    appeal_level: AppealLevel
    grounds: str
    status: AppealStatus
    decision_notes: str | None
    reviewed_by_id: int | None
    filed_at: datetime
    due_date: datetime
    decided_at: datetime | None
    created_at: datetime
    updated_at: datetime
