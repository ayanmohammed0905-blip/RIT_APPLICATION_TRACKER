"""Department SQLAlchemy model."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.user import User


class Department(TimestampMixin, Base):
    """Government department / public authority handling RTI applications."""

    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    pio_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1", nullable=False)

    # Relationships
    officers: Mapped[list["User"]] = relationship(
        "User",
        back_populates="department",
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="department",
    )

    def __repr__(self) -> str:
        return f"<Department id={self.id} code={self.code!r}>"
