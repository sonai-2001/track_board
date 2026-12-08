"""create projects table

Revision ID: 802110aba997
Revises: 801a03d59623
Create Date: 2026-12-08 18:55:18.220837
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "802110aba997"
down_revision: str | None = "801a03d59623"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the projects table and its reference to users."""
    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("created_by_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by_id"], ["users.id"], name=op.f("fk_projects_created_by_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_projects")),
    )


def downgrade() -> None:
    """Remove the projects table."""
    op.drop_table("projects")
