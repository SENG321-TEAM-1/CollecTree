"""Create the initial schema: every table of docs/architecture/domain-model.md, section 2.

Later schema changes are new revisions on top of this one.

Revision ID: 0001
Revises:
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "diecast_models",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("brand", sa.String(length=50), nullable=False),
        sa.Column("scale", sa.String(length=10), nullable=False),
        sa.Column("series", sa.String(length=100), nullable=True),
        sa.Column("image_url", sa.String(length=500), nullable=True),
        sa.Column("search_keyword", sa.String(length=200), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_diecast_models")),
        sa.UniqueConstraint("search_keyword", name=op.f("uq_diecast_models_search_keyword")),
    )
    op.create_index(op.f("ix_diecast_models_brand"), "diecast_models", ["brand"], unique=False)
    op.create_table(
        "exchange_rates",
        sa.Column("rate_date", sa.Date(), nullable=False),
        sa.Column("usd_to_try", sa.Numeric(precision=12, scale=4), nullable=False),
        sa.Column("source", sa.String(length=20), nullable=False),
        sa.Column("is_stale", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("rate_date", name=op.f("pk_exchange_rates")),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(length=30), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=100), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
    )
    op.create_index(
        "uq_users_email_lower", "users", [sa.literal_column("lower(email)")], unique=True
    )
    op.create_index(
        "uq_users_username_lower", "users", [sa.literal_column("lower(username)")], unique=True
    )
    op.create_table(
        "collection_items",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("model_id", sa.Integer(), nullable=False),
        sa.Column("purchase_price", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("purchase_date", sa.Date(), nullable=False),
        sa.Column("open_for_trade", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column(
            "added_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.Column("removed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "purchase_price >= 0", name=op.f("ck_collection_items_purchase_price_not_negative")
        ),
        sa.ForeignKeyConstraint(
            ["model_id"],
            ["diecast_models.id"],
            name=op.f("fk_collection_items_model_id_diecast_models"),
        ),
        sa.ForeignKeyConstraint(
            ["owner_id"], ["users.id"], name=op.f("fk_collection_items_owner_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_collection_items")),
    )
    op.create_index(
        op.f("ix_collection_items_model_id"), "collection_items", ["model_id"], unique=False
    )
    op.create_index(
        op.f("ix_collection_items_owner_id"), "collection_items", ["owner_id"], unique=False
    )
    op.create_table(
        "conversations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_a_id", sa.Integer(), nullable=False),
        sa.Column("user_b_id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("user_a_id < user_b_id", name=op.f("ck_conversations_users_ordered")),
        sa.ForeignKeyConstraint(
            ["user_a_id"], ["users.id"], name=op.f("fk_conversations_user_a_id_users")
        ),
        sa.ForeignKeyConstraint(
            ["user_b_id"], ["users.id"], name=op.f("fk_conversations_user_b_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_conversations")),
        sa.UniqueConstraint("user_a_id", "user_b_id", name="uq_conversations_pair"),
    )
    op.create_table(
        "price_snapshots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("model_id", sa.Integer(), nullable=False),
        sa.Column("price_date", sa.Date(), nullable=False),
        sa.Column("price_usd", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("price_try", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("rate_date", sa.Date(), nullable=True),
        sa.Column("source", sa.String(length=10), nullable=False),
        sa.Column("sample_size", sa.Integer(), nullable=True),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "source IN ('ebay', 'seed', 'mock')", name=op.f("ck_price_snapshots_source_known")
        ),
        sa.CheckConstraint(
            "price_try >= 0", name=op.f("ck_price_snapshots_price_try_not_negative")
        ),
        sa.ForeignKeyConstraint(
            ["model_id"],
            ["diecast_models.id"],
            name=op.f("fk_price_snapshots_model_id_diecast_models"),
        ),
        sa.ForeignKeyConstraint(
            ["rate_date"],
            ["exchange_rates.rate_date"],
            name=op.f("fk_price_snapshots_rate_date_exchange_rates"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_price_snapshots")),
        sa.UniqueConstraint("model_id", "price_date", name="uq_price_snapshots_model_day"),
    )
    op.create_table(
        "messages",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("conversation_id", sa.Integer(), nullable=False),
        sa.Column("sender_id", sa.Integer(), nullable=False),
        sa.Column("text", sa.String(length=1000), nullable=False),
        sa.Column(
            "sent_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.CheckConstraint("length(text) BETWEEN 1 AND 1000", name=op.f("ck_messages_text_length")),
        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["conversations.id"],
            name=op.f("fk_messages_conversation_id_conversations"),
        ),
        sa.ForeignKeyConstraint(
            ["sender_id"], ["users.id"], name=op.f("fk_messages_sender_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_messages")),
    )
    op.create_index(
        "ix_messages_conversation_sent", "messages", ["conversation_id", "sent_at"], unique=False
    )
    op.create_table(
        "offers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sender_id", sa.Integer(), nullable=False),
        sa.Column("receiver_id", sa.Integer(), nullable=False),
        sa.Column("target_item_id", sa.Integer(), nullable=False),
        sa.Column(
            "cash_amount",
            sa.Numeric(precision=12, scale=2),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "status", sa.String(length=10), server_default=sa.text("'PENDING'"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('PENDING', 'ACCEPTED', 'REJECTED', 'WITHDRAWN', 'CANCELLED')",
            name=op.f("ck_offers_status_known"),
        ),
        sa.CheckConstraint("cash_amount >= 0", name=op.f("ck_offers_cash_amount_not_negative")),
        sa.CheckConstraint(
            "sender_id <> receiver_id", name=op.f("ck_offers_sender_is_not_receiver")
        ),
        sa.ForeignKeyConstraint(
            ["receiver_id"], ["users.id"], name=op.f("fk_offers_receiver_id_users")
        ),
        sa.ForeignKeyConstraint(
            ["sender_id"], ["users.id"], name=op.f("fk_offers_sender_id_users")
        ),
        sa.ForeignKeyConstraint(
            ["target_item_id"],
            ["collection_items.id"],
            name=op.f("fk_offers_target_item_id_collection_items"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_offers")),
    )
    op.create_index(op.f("ix_offers_receiver_id"), "offers", ["receiver_id"], unique=False)
    op.create_index(op.f("ix_offers_sender_id"), "offers", ["sender_id"], unique=False)
    op.create_index(op.f("ix_offers_target_item_id"), "offers", ["target_item_id"], unique=False)
    op.create_table(
        "offer_items",
        sa.Column("offer_id", sa.Integer(), nullable=False),
        sa.Column("item_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["item_id"],
            ["collection_items.id"],
            name=op.f("fk_offer_items_item_id_collection_items"),
        ),
        sa.ForeignKeyConstraint(
            ["offer_id"], ["offers.id"], name=op.f("fk_offer_items_offer_id_offers")
        ),
        sa.PrimaryKeyConstraint("offer_id", "item_id", name=op.f("pk_offer_items")),
    )


def downgrade() -> None:
    op.drop_table("offer_items")
    op.drop_index(op.f("ix_offers_target_item_id"), table_name="offers")
    op.drop_index(op.f("ix_offers_sender_id"), table_name="offers")
    op.drop_index(op.f("ix_offers_receiver_id"), table_name="offers")
    op.drop_table("offers")
    op.drop_index("ix_messages_conversation_sent", table_name="messages")
    op.drop_table("messages")
    op.drop_table("price_snapshots")
    op.drop_table("conversations")
    op.drop_index(op.f("ix_collection_items_owner_id"), table_name="collection_items")
    op.drop_index(op.f("ix_collection_items_model_id"), table_name="collection_items")
    op.drop_table("collection_items")
    op.drop_index("uq_users_username_lower", table_name="users")
    op.drop_index("uq_users_email_lower", table_name="users")
    op.drop_table("users")
    op.drop_table("exchange_rates")
    op.drop_index(op.f("ix_diecast_models_brand"), table_name="diecast_models")
    op.drop_table("diecast_models")
