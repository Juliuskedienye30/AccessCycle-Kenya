"""Add partner-job source and accessibility evidence fields."""
from alembic import op
import sqlalchemy as sa


revision = "91d2a4c7e610"
down_revision = "74c5e1d3a9b2"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("job", schema=None) as batch_op:
        batch_op.add_column(sa.Column("source_type", sa.String(length=30), server_default="employer", nullable=False))
        batch_op.add_column(sa.Column("source_name", sa.String(length=120), nullable=True))
        batch_op.add_column(sa.Column("external_id", sa.String(length=200), nullable=True))
        batch_op.add_column(sa.Column("source_url", sa.String(length=500), nullable=True))
        batch_op.add_column(sa.Column("accessibility_details", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("accessibility_evidence", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("accessibility_verified", sa.Boolean(), server_default=sa.text("false"), nullable=False))


def downgrade():
    with op.batch_alter_table("job", schema=None) as batch_op:
        batch_op.drop_column("accessibility_verified")
        batch_op.drop_column("accessibility_evidence")
        batch_op.drop_column("accessibility_details")
        batch_op.drop_column("source_url")
        batch_op.drop_column("external_id")
        batch_op.drop_column("source_name")
        batch_op.drop_column("source_type")
