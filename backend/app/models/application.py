"""RTI Application SQLAlchemy model and status enumeration."""

from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, enum_values

if TYPE_CHECKING:
    from app.models.appeal import Appeal
    from app.models.assignment import Assignment
    from app.models.attachment import Attachment
    from app.models.department import Department
    from app.models.reply import Reply
    from app.models.status_history import StatusHistory
    from app.models.user import User


class ApplicationStatus(str, Enum):
    """Canonical lifecycle statuses for an RTI application."""

    SUBMITTED = "submitted"
    ASSIGNED = "assigned"
    UNDER_REVIEW = "under_review"
    INFO_REQUESTED = "info_requested"
    IN_PROGRESS = "in_progress"
    REPLIED = "replied"
    APPROVED = "approved"
    REJECTED = "rejected"
    TRANSFERRED = "transferred"
    APPEALED = "appealed"
    CLOSED = "closed"


class Application(TimestampMixin, Base):
    """Right to Information (RTI) application filed by a citizen."""

    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    app_no: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    citizen_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    assigned_officer_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    applicant_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_bpl: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", nullable=False)
    is_urgent: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", nullable=False)
    status: Mapped[ApplicationStatus] = mapped_column(
        SAEnum(ApplicationStatus, name="application_status_enum", values_callable=enum_values),
        default=ApplicationStatus.SUBMITTED,
        server_default=ApplicationStatus.SUBMITTED.value,
        index=True,
        nullable=False,
    )
    filed_on: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    due_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True,
        nullable=False,
    )
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    citizen: Mapped["User"] = relationship(
        "User",
        back_populates="applications",
        foreign_keys=[citizen_id],
    )
    department: Mapped["Department"] = relationship(
        "Department",
        back_populates="applications",
    )
    assigned_officer: Mapped["User | None"] = relationship(
        "User",
        back_populates="assigned_applications",
        foreign_keys=[assigned_officer_id],
    )
    assignments: Mapped[list["Assignment"]] = relationship(
        "Assignment",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="Assignment.assigned_at.desc()",
    )
    attachments: Mapped[list["Attachment"]] = relationship(
        "Attachment",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="Attachment.created_at.asc()",
    )
    replies: Mapped[list["Reply"]] = relationship(
        "Reply",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="Reply.created_at.asc()",
    )
    appeals: Mapped[list["Appeal"]] = relationship(
        "Appeal",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="Appeal.filed_at.desc()",
    )
    status_history: Mapped[list["StatusHistory"]] = relationship(
        "StatusHistory",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="StatusHistory.created_at.asc()",
    )

    def __repr__(self) -> str:
        return f"<Application id={self.id} app_no={self.app_no!r} status={self.status.value!r}>"
