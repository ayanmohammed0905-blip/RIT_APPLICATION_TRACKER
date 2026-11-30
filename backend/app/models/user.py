"""User SQLAlchemy model and role enumeration."""

from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum as SAEnum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, enum_values

if TYPE_CHECKING:
    from app.models.appeal import Appeal
    from app.models.application import Application
    from app.models.assignment import Assignment
    from app.models.department import Department
    from app.models.reply import Reply
    from app.models.status_history import StatusHistory


class UserRole(str, Enum):
    """Supported user roles in the RTI Application Tracker."""

    CITIZEN = "citizen"
    OFFICER = "officer"
    ADMIN = "admin"


class User(TimestampMixin, Base):
    """User account for citizens, Public Information Officers (PIOs), and admins."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, name="user_role_enum", values_callable=enum_values),
        index=True,
        nullable=False,
    )
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1", nullable=False)

    # Relationships
    department: Mapped["Department | None"] = relationship(
        "Department",
        back_populates="officers",
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="citizen",
        foreign_keys="Application.citizen_id",
    )
    assigned_applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="assigned_officer",
        foreign_keys="Application.assigned_officer_id",
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment",
        back_populates="officer",
        foreign_keys="Assignment.officer_id",
    )
    replies: Mapped[list["Reply"]] = relationship(
        "Reply",
        back_populates="author",
    )
    appeals: Mapped[list["Appeal"]] = relationship(
        "Appeal",
        back_populates="appellant",
        foreign_keys="Appeal.appellant_id",
    )
    status_changes: Mapped[list["StatusHistory"]] = relationship(
        "StatusHistory",
        back_populates="changed_by",
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r} role={self.role.value!r}>"
