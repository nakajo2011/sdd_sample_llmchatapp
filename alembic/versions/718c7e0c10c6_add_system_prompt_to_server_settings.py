"""Add system_prompt to server_settings

Revision ID: 718c7e0c10c6
Revises: d077cb56c15c
Create Date: 2025-09-14 17:02:23.551772

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '718c7e0c10c6'
down_revision: Union[str, Sequence[str], None] = 'd077cb56c15c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add system_prompt column to server_settings table
    op.add_column('server_settings', sa.Column('system_prompt', sa.Text(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    # Remove system_prompt column from server_settings table
    op.drop_column('server_settings', 'system_prompt')
