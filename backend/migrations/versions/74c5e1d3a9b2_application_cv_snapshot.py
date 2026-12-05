"""Store the CV fields reviewed and shared with a job application."""
from alembic import op
import sqlalchemy as sa


revision = "74c5e1d3a9b2"
down_revision = "6c7c1bebe940"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("application", schema=None) as batch_op:
        batch_op.add_column(sa.Column("cv_snapshot", sa.JSON(), nullable=True))


def downgrade():
    with op.batch_alter_table("application", schema=None) as batch_op:
        batch_op.drop_column("cv_snapshot")
