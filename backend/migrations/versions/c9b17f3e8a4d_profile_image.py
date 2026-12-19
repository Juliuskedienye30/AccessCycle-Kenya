"""Persist user profile images."""

from alembic import op
import sqlalchemy as sa


revision = "c9b17f3e8a4d"
down_revision = "f7c1c208db1a"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("user", sa.Column("profile_image", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("user", "profile_image")
