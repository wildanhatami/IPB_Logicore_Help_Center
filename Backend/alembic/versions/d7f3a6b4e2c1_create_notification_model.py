"""create notification model

Revision ID: d7f3a6b4e2c1
Revises: b4f2d1a9c7e0
Create Date: 2026-05-29 00:00:01.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "d7f3a6b4e2c1"
down_revision: Union[str, Sequence[str], None] = "b4f2d1a9c7e0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Replace the old legacy notification table with the new ticket-based schema.
    op.execute("DROP TABLE IF EXISTS notifikasi CASCADE")
    op.create_table(
        "notifikasi",
        sa.Column("id_notifikasi", sa.Integer(), nullable=False),
        sa.Column("id_user", sa.Integer(), nullable=False),
        sa.Column("id_ticket", sa.Integer(), nullable=True),
        sa.Column("jenis", sa.String(), nullable=False),
        sa.Column("judul", sa.String(), nullable=False),
        sa.Column("pesan", sa.Text(), nullable=False),
        sa.Column("email_tujuan", sa.String(), nullable=False),
        sa.Column("status_baca", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("status_kirim", sa.String(), nullable=False, server_default="PENDING"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True, server_default=sa.text("now()")),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["id_ticket"], ["tickets.id"]),
        sa.ForeignKeyConstraint(["id_user"], ["users.id_user"]),
        sa.PrimaryKeyConstraint("id_notifikasi"),
    )
    op.create_index(op.f("ix_notifikasi_id_notifikasi"), "notifikasi", ["id_notifikasi"], unique=False)
    op.create_index(op.f("ix_notifikasi_id_ticket"), "notifikasi", ["id_ticket"], unique=False)
    op.create_index(op.f("ix_notifikasi_id_user"), "notifikasi", ["id_user"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_notifikasi_id_user"), table_name="notifikasi")
    op.drop_index(op.f("ix_notifikasi_id_ticket"), table_name="notifikasi")
    op.drop_index(op.f("ix_notifikasi_id_notifikasi"), table_name="notifikasi")
    op.drop_table("notifikasi")
