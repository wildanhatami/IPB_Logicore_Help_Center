"""drop legacy tables

Revision ID: b4f2d1a9c7e0
Revises: 3559e7192bf6
Create Date: 2026-05-29 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b4f2d1a9c7e0"
down_revision: Union[str, Sequence[str], None] = "3559e7192bf6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Drop legacy tables that are no longer represented by active SQLAlchemy models.
    # Ordered from child to parent to avoid foreign key dependency issues.
    op.execute("DROP TABLE IF EXISTS komentar CASCADE")
    op.execute("DROP TABLE IF EXISTS notifikasi CASCADE")
    op.execute("DROP TABLE IF EXISTS pengajuan CASCADE")
    op.execute("DROP TABLE IF EXISTS jenis_pengajuan CASCADE")


def downgrade() -> None:
    """Downgrade schema."""
    raise NotImplementedError(
        "Irreversible migration: legacy tables komentar, notifikasi, pengajuan, "
        "and jenis_pengajuan were dropped."
    )
