"""Use one global grievance URL and remove ticket subject.

Revision ID: 20261205_003
Revises: 20261202_002
Create Date: 2026-12-05

"""

import uuid

from alembic import op
import sqlalchemy as sa


revision = "20261205_003"
down_revision = "20261202_002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("tickets", "subject")
    op.alter_column(
        "tickets",
        "submitter_name",
        existing_type=sa.String(length=255),
        nullable=True,
    )
    op.drop_index(op.f("ix_departments_qr_token"), table_name="departments")
    op.drop_column("departments", "qr_token")


def downgrade() -> None:
    # The removed department tokens and ticket text cannot be restored; replacements
    # let the previous non-null schema be re-created if this migration is rolled back.
    op.add_column(
        "departments",
        sa.Column("qr_token", sa.String(length=255), nullable=True),
    )
    connection = op.get_bind()
    department_ids = list(
        connection.execute(sa.text("SELECT id FROM departments ORDER BY id")).scalars()
    )
    for department_id in department_ids:
        connection.execute(
            sa.text("UPDATE departments SET qr_token = :token WHERE id = :id"),
            {"token": f"legacy-{uuid.uuid4().hex}", "id": department_id},
        )
    op.alter_column(
        "departments",
        "qr_token",
        existing_type=sa.String(length=255),
        nullable=False,
    )
    op.create_index(
        op.f("ix_departments_qr_token"),
        "departments",
        ["qr_token"],
        unique=True,
    )

    op.add_column(
        "tickets",
        sa.Column("subject", sa.String(length=255), nullable=True),
    )
    connection.execute(
        sa.text("UPDATE tickets SET subject = '[Removed]' WHERE subject IS NULL")
    )
    op.alter_column(
        "tickets",
        "subject",
        existing_type=sa.String(length=255),
        nullable=False,
    )
    connection.execute(
        sa.text(
            "UPDATE tickets SET submitter_name = 'Not provided' "
            "WHERE submitter_name IS NULL"
        )
    )
    op.alter_column(
        "tickets",
        "submitter_name",
        existing_type=sa.String(length=255),
        nullable=False,
    )
