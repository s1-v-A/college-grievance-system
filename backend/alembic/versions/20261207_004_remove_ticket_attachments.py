"""Remove ticket attachment metadata.

Revision ID: 20261207_004
Revises: 20261205_003
Create Date: 2026-12-07

"""

from alembic import op
import sqlalchemy as sa


revision = "20261207_004"
down_revision = "20261205_003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("tickets", "attachment_path")
    op.drop_column("tickets", "attachment_size")
    op.drop_column("tickets", "attachment_content_type")
    op.drop_column("tickets", "attachment_stored_name")
    op.drop_column("tickets", "attachment_original_name")


def downgrade() -> None:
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
