"""add shared profile media fields

Revision ID: 6a1c2e9f4b70
Revises: 4d9a7c2b1f60
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "6a1c2e9f4b70"
down_revision: Union[str, Sequence[str], None] = "4d9a7c2b1f60"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("profile_picture", sa.Text(), nullable=True))
    op.add_column("users", sa.Column("profile_background", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "profile_background")
    op.drop_column("users", "profile_picture")
