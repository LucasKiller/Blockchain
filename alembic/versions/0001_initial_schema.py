"""Initial PyChain Escrow schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-05-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("wallet_address", sa.String(length=42), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("wallet_address"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
    op.create_index(op.f("ix_users_wallet_address"), "users", ["wallet_address"], unique=False)

    op.create_table(
        "escrows",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("client_id", sa.Integer(), nullable=False),
        sa.Column("provider_wallet_address", sa.String(length=42), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("total_amount_eth", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column(
            "status",
            sa.Enum("CREATED", "FUNDED", "IN_PROGRESS", "COMPLETED", "DISPUTED", "CANCELLED", name="escrow_status"),
            nullable=False,
        ),
        sa.Column("deposit_tx_hash", sa.String(length=66), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deadline_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["client_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("deposit_tx_hash"),
    )
    op.create_index(op.f("ix_escrows_client_id"), "escrows", ["client_id"], unique=False)
    op.create_index(op.f("ix_escrows_id"), "escrows", ["id"], unique=False)
    op.create_index(op.f("ix_escrows_provider_wallet_address"), "escrows", ["provider_wallet_address"], unique=False)
    op.create_index(op.f("ix_escrows_status"), "escrows", ["status"], unique=False)

    op.create_table(
        "milestones",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("escrow_id", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("amount_eth", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column(
            "status",
            sa.Enum("PENDING", "APPROVED", "PAID", "DISPUTED", name="milestone_status"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["escrow_id"], ["escrows.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_milestones_escrow_id"), "milestones", ["escrow_id"], unique=False)
    op.create_index(op.f("ix_milestones_id"), "milestones", ["id"], unique=False)
    op.create_index(op.f("ix_milestones_status"), "milestones", ["status"], unique=False)

    op.create_table(
        "blockchain_transactions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("escrow_id", sa.Integer(), nullable=False),
        sa.Column("tx_hash", sa.String(length=66), nullable=False),
        sa.Column("from_address", sa.String(length=42), nullable=False),
        sa.Column("to_address", sa.String(length=42), nullable=False),
        sa.Column("amount_eth", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("block_number", sa.Integer(), nullable=True),
        sa.Column("confirmed", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["escrow_id"], ["escrows.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tx_hash"),
    )
    op.create_index(op.f("ix_blockchain_transactions_escrow_id"), "blockchain_transactions", ["escrow_id"], unique=False)
    op.create_index(op.f("ix_blockchain_transactions_from_address"), "blockchain_transactions", ["from_address"], unique=False)
    op.create_index(op.f("ix_blockchain_transactions_id"), "blockchain_transactions", ["id"], unique=False)
    op.create_index(op.f("ix_blockchain_transactions_to_address"), "blockchain_transactions", ["to_address"], unique=False)
    op.create_index(op.f("ix_blockchain_transactions_tx_hash"), "blockchain_transactions", ["tx_hash"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_blockchain_transactions_tx_hash"), table_name="blockchain_transactions")
    op.drop_index(op.f("ix_blockchain_transactions_to_address"), table_name="blockchain_transactions")
    op.drop_index(op.f("ix_blockchain_transactions_id"), table_name="blockchain_transactions")
    op.drop_index(op.f("ix_blockchain_transactions_from_address"), table_name="blockchain_transactions")
    op.drop_index(op.f("ix_blockchain_transactions_escrow_id"), table_name="blockchain_transactions")
    op.drop_table("blockchain_transactions")
    op.drop_index(op.f("ix_milestones_status"), table_name="milestones")
    op.drop_index(op.f("ix_milestones_id"), table_name="milestones")
    op.drop_index(op.f("ix_milestones_escrow_id"), table_name="milestones")
    op.drop_table("milestones")
    op.drop_index(op.f("ix_escrows_status"), table_name="escrows")
    op.drop_index(op.f("ix_escrows_provider_wallet_address"), table_name="escrows")
    op.drop_index(op.f("ix_escrows_id"), table_name="escrows")
    op.drop_index(op.f("ix_escrows_client_id"), table_name="escrows")
    op.drop_table("escrows")
    op.drop_index(op.f("ix_users_wallet_address"), table_name="users")
    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

