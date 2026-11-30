"""Pydantic schemas for users, registration, login, and JWT tokens."""

from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, BaseModel, EmailStr, Field

from app.models.user import UserRole
from app.schemas.common import ORMBaseSchema


class RegisterRequest(BaseModel):
    """Public registration payload for citizen accounts only."""

    name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=20)


class LoginRequest(BaseModel):
    """Email/password authentication payload."""

    email: EmailStr
    password: str = Field(..., min_length=1)


class AdminUserCreate(BaseModel):
    """Admin-only payload to create an officer (PIO) or admin account."""

    name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=20)
    role: Literal["officer", "admin"]
    department_id: int | None = None


class UserUpdate(BaseModel):
    """Payload to update user profile or status."""

    name: str | None = Field(default=None, min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=20)
    department_id: int | None = None
    is_active: bool | None = None


class UserRead(ORMBaseSchema):
    """Public user representation (never exposes password_hash)."""

    id: int
    name: str = Field(..., validation_alias=AliasChoices("name", "full_name"))
    email: EmailStr
    phone: str | None
    role: UserRole
    department_id: int | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LoginUserSummary(ORMBaseSchema):
    """Minimal authenticated user identity returned on login."""

    id: int
    name: str = Field(..., validation_alias=AliasChoices("name", "full_name"))
    role: UserRole


class TokenResponse(BaseModel):
    """JWT access token response returned by POST /auth/login."""

    access_token: str
    token_type: str = "bearer"
    user: LoginUserSummary
