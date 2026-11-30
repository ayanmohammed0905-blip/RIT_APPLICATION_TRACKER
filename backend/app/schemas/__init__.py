"""Re-export Pydantic schemas for convenient imports."""

from app.schemas.appeal import AppealCreate, AppealDecisionUpdate, AppealRead
from app.schemas.application import (
    ApplicationCreate,
    ApplicationDetailRead,
    ApplicationRead,
    ApplicationStatusUpdate,
    ApplicationUpdate,
)
from app.schemas.assignment import AssignmentCreate, AssignmentRead
from app.schemas.common import HealthResponse, MessageResponse, ORMBaseSchema
from app.schemas.department import DepartmentCreate, DepartmentRead, DepartmentUpdate
from app.schemas.reply import ReplyCreate, ReplyRead
from app.schemas.status_history import StatusHistoryRead
from app.schemas.user import (
    AdminUserCreate,
    LoginRequest,
    LoginUserSummary,
    RegisterRequest,
    TokenResponse,
    UserRead,
    UserUpdate,
)

__all__ = [
    "AdminUserCreate",
    "AppealCreate",
    "AppealDecisionUpdate",
    "AppealRead",
    "ApplicationCreate",
    "ApplicationDetailRead",
    "ApplicationRead",
    "ApplicationStatusUpdate",
    "ApplicationUpdate",
    "AssignmentCreate",
    "AssignmentRead",
    "DepartmentCreate",
    "DepartmentRead",
    "DepartmentUpdate",
    "HealthResponse",
    "LoginRequest",
    "LoginUserSummary",
    "MessageResponse",
    "ORMBaseSchema",
    "RegisterRequest",
    "ReplyCreate",
    "ReplyRead",
    "StatusHistoryRead",
    "TokenResponse",
    "UserRead",
    "UserUpdate",
]
