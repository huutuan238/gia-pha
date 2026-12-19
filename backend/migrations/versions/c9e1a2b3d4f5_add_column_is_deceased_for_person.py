"""add column is_deceased for person

Revision ID: c9e1a2b3d4f5
Revises: b7f3e2d1c4a9
Create Date: 2026-12-19 10:00:00.000000

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "c9e1a2b3d4f5"
down_revision = "b7f3e2d1c4a9"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("persons", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "is_deceased",
                sa.Boolean(),
                nullable=False,
                server_default="false",
            )
        )
    # Người đã có ngày mất thì coi là đã mất
    op.execute(
        """
        UPDATE persons
        SET is_deceased = true
        WHERE death_day IS NOT NULL
           OR death_month IS NOT NULL
           OR death_year IS NOT NULL
        """
    )


def downgrade():
    with op.batch_alter_table("persons", schema=None) as batch_op:
        batch_op.drop_column("is_deceased")
