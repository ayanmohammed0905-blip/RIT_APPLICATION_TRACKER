"""Add applicant_address, is_bpl, is_urgent and normalize application status enum.

Revision ID: 20261130_0002
Revises: 20261130_0001
Create Date: 2026-11-30 20:10:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "20261130_0002"
down_revision: Union[str, Sequence[str], None] = "20261130_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

OLD_STATUS_ENUM = sa.Enum(
    "Submitted",
    "Assigned",
    "In Progress",
    "Replied",
    "Rejected",
    "Transferred",
    "Appealed",
    "Closed",
    name="application_status_enum",
)

NEW_STATUS_ENUM = sa.Enum(
    "submitted",
    "assigned",
    "under_review",
    "info_requested",
    "in_progress",
    "replied",
    "approved",
    "rejected",
    "transferred",
    "appealed",
    "closed",
    name="application_status_enum",
)


def upgrade() -> None:
    """Add filing fields and update status enum values on applications."""
    op.add_column("applications", sa.Column("applicant_address", sa.Text(), nullable=True))
    op.add_column(
        "applications",
        sa.Column("is_bpl", sa.Boolean(), server_default=sa.text("0"), nullable=False),
    )
    op.add_column(
        "applications",
        sa.Column("is_urgent", sa.Boolean(), server_default=sa.text("0"), nullable=False),
    )
    op.alter_column(
        "applications",
        "status",
        existing_type=OLD_STATUS_ENUM,
        type_=NEW_STATUS_ENUM,
        existing_nullable=False,
        nullable=False,
        existing_server_default="Submitted",
        server_default="submitted",
    )


def downgrade() -> None:
    """Revert filing fields and application status enum values."""
    op.alter_column(
        "applications",
        "status",
        existing_type=NEW_STATUS_ENUM,
        type_=OLD_STATUS_ENUM,
        existing_nullable=False,
        nullable=False,
        existing_server_default="submitted",
        server_default="Submitted",
    )
    op.drop_column("applications", "is_urgent")
    op.drop_column("applications", "is_bpl")
    op.drop_column("applications", "applicant_address")
