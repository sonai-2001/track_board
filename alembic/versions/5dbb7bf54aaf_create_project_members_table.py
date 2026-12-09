"""create project members table

Revision ID: 5dbb7bf54aaf
Revises: 802110aba997
Create Date: 2026-12-09 19:39:30.906753
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "5dbb7bf54aaf"
down_revision: str | None = "802110aba997"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the membership table and its references."""
    op.create_table(
        "project_members",
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            name=op.f("fk_project_members_project_id_projects"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_project_members_user_id_users")
        ),
        sa.PrimaryKeyConstraint("project_id", "user_id", name=op.f("pk_project_members")),
    )


def downgrade() -> None:
    """Remove the membership table."""
    op.drop_table("project_members")
