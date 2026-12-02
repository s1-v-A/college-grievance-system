"""Add ticket attachment metadata

Revision ID: 20261202_002
Revises: 20261202_001
Create Date: 2026-12-02

"""

from alembic import op
import sqlalchemy as sa


revision = "20261202_002"
down_revision = "20261202_001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "tickets",
        sa.Column("attachment_original_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "tickets",
        sa.Column("attachment_stored_name", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "tickets",
        sa.Column("attachment_content_type", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "tickets",
        sa.Column("attachment_size", sa.Integer(), nullable=True),
    )
    op.add_column(
        "tickets",
        sa.Column("attachment_path", sa.String(length=1024), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("tickets", "attachment_path")
    op.drop_column("tickets", "attachment_size")
    op.drop_column("tickets", "attachment_content_type")
    op.drop_column("tickets", "attachment_stored_name")
    op.drop_column("tickets", "attachment_original_name")
