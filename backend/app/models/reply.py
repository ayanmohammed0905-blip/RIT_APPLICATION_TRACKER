"""Application reply SQLAlchemy model and reply type enumeration."""

from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, enum_values

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.user import User


class ReplyType(str, Enum):
    """Category of correspondence on an RTI application."""

    INTERIM = "interim"
    FINAL = "final"
    CLARIFICATION = "clarification"
    REJECTION = "rejection"


class Reply(TimestampMixin, Base):
    """Official PIO reply or follow-up message attached to an RTI application."""

    __tablename__ = "replies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    reply_type: Mapped[ReplyType] = mapped_column(
        SAEnum(ReplyType, name="reply_type_enum", values_callable=enum_values),
        default=ReplyType.FINAL,
        server_default=ReplyType.FINAL.value,
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    attachment_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1", nullable=False)

    # Relationships
    application: Mapped["Application"] = relationship("Application", back_populates="replies")
    author: Mapped["User"] = relationship("User", back_populates="replies")

    def __repr__(self) -> str:
        return f"<Reply id={self.id} application_id={self.application_id} type={self.reply_type.value!r}>"
