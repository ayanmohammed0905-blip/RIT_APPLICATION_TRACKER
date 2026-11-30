"""Pydantic schemas for users and JWT authentication."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole
from app.schemas.common import ORMBaseSchema


class UserBase(BaseModel):
    """Shared user attributes."""

    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)


class UserCreate(UserBase):
    """Payload to register or create a user."""

    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole = UserRole.CITIZEN
    department_id: int | None = None


class UserUpdate(BaseModel):
    """Payload to update user profile or status."""

    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=20)
    department_id: int | None = None
    is_active: bool | None = None


class UserRead(ORMBaseSchema, UserBase):
    """Public user representation (never exposes password_hash)."""

    id: int
    role: UserRole
    department_id: int | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LoginRequest(BaseModel):
    """Email/password authentication payload."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT access token response."""

    access_token: str
    token_type: str = "bearer"
    user: UserRead
