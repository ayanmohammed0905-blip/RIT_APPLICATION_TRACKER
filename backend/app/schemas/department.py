"""Pydantic schemas for departments."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMBaseSchema


class DepartmentBase(BaseModel):
    """Shared department attributes."""

    name: str = Field(..., min_length=2, max_length=150)
    code: str = Field(..., min_length=2, max_length=30)
    description: str | None = None
    pio_email: EmailStr | None = None
    is_active: bool = True


class DepartmentCreate(DepartmentBase):
    """Payload to create a new department."""


class DepartmentUpdate(BaseModel):
    """Payload to partially update a department."""

    name: str | None = Field(default=None, min_length=2, max_length=150)
    code: str | None = Field(default=None, min_length=2, max_length=30)
    description: str | None = None
    pio_email: EmailStr | None = None
    is_active: bool | None = None


class DepartmentSummary(ORMBaseSchema):
    """Public department summary returned by GET /departments and application details."""

    id: int
    name: str
    code: str
    description: str | None


class DepartmentRead(ORMBaseSchema, DepartmentBase):
    """Full serialized department representation."""

    id: int
    created_at: datetime
    updated_at: datetime
