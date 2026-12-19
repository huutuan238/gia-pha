"""add column grave_location for person

Revision ID: b7f3e2d1c4a9
Revises: 97081ac39dea
Create Date: 2026-12-18 20:10:00.000000

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "b7f3e2d1c4a9"
down_revision = "97081ac39dea"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("persons", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("grave_location", sa.String(length=255), nullable=True)
        )


def downgrade():
    with op.batch_alter_table("persons", schema=None) as batch_op:
        batch_op.drop_column("grave_location")
