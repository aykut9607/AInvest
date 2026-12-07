"""4.4: missed trades belong to an account, so a fresh ledger (a new account) starts without the older notes

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-07
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # nullable: the notes made before this revision belong to no account and are no longer read
    op.add_column("virtual_missed_trades", sa.Column("account_id", sa.String(36), sa.ForeignKey("virtual_accounts.id"), nullable=True))
    op.create_index("ix_virtual_missed_trades_account_asset", "virtual_missed_trades", ["account_id", "asset"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_virtual_missed_trades_account_asset", table_name="virtual_missed_trades")
    op.drop_column("virtual_missed_trades", "account_id")
