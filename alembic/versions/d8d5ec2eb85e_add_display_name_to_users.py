"""add display name to users

Revision ID: d8d5ec2eb85e
Revises: 20261202_0001
Create Date: 2026-12-04 20:12:06.635261
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "d8d5ec2eb85e"
down_revision: str | None = "20261202_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Apply the migration."""
    op.add_column(
        "users",
        sa.Column("display_name", sa.String(length=100), nullable=True),
    )


def downgrade() -> None:
    """Reverse the migration."""
    op.drop_column("users", "display_name")
