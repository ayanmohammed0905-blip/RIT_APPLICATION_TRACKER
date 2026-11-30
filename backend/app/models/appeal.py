"""RTI Appeal SQLAlchemy model and enumerations."""

from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, enum_values

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.user import User


class AppealLevel(str, Enum):
    """Statutory appeal tier under RTI."""

    FIRST_APPEAL = "first_appeal"
    SECOND_APPEAL = "second_appeal"


class AppealStatus(str, Enum):
    """Lifecycle states of an RTI appeal."""

    FILED = "filed"
    UNDER_REVIEW = "under_review"
    UPHELD = "upheld"
    OVERTURNED = "overturned"
    DISMISSED = "dismissed"


class Appeal(TimestampMixin, Base):
    """Citizen appeal filed against a delayed, incomplete, or rejected RTI application."""

    __tablename__ = "appeals"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    appellant_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    appeal_level: Mapped[AppealLevel] = mapped_column(
        SAEnum(AppealLevel, name="appeal_level_enum", values_callable=enum_values),
        default=AppealLevel.FIRST_APPEAL,
        server_default=AppealLevel.FIRST_APPEAL.value,
        nullable=False,
    )
    grounds: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[AppealStatus] = mapped_column(
        SAEnum(AppealStatus, name="appeal_status_enum", values_callable=enum_values),
        default=AppealStatus.FILED,
        server_default=AppealStatus.FILED.value,
        index=True,
        nullable=False,
    )
    decision_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    filed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    application: Mapped["Application"] = relationship("Application", back_populates="appeals")
    appellant: Mapped["User"] = relationship(
        "User",
        back_populates="appeals",
        foreign_keys=[appellant_id],
    )
    reviewed_by: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[reviewed_by_id],
    )

    def __repr__(self) -> str:
        return f"<Appeal id={self.id} application_id={self.application_id} status={self.status.value!r}>"
