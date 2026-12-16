from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261216_0007"
down_revision: Union[str, None] = "20261210_0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("conversations", sa.Column("share_token", sa.String(length=64), nullable=True))
    op.add_column("conversations", sa.Column("is_shared", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_index("ix_conversations_share_token", "conversations", ["share_token"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_conversations_share_token", table_name="conversations")
    op.drop_column("conversations", "is_shared")
    op.drop_column("conversations", "share_token")
