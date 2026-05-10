"""Initial schema: sources, feed_items, user_feedback

Revision ID: 001
Revises:
Create Date: 2026-05-09
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "sources",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("url", sa.String, nullable=False),
        sa.Column("category", sa.String, nullable=False),
        sa.Column("status", sa.String, nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("last_scraped_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_sources_status", "sources", ["status"])

    op.create_table(
        "feed_items",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("source_id", sa.Integer, sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("title", sa.String, nullable=False),
        sa.Column("url", sa.String, nullable=False, unique=True),
        sa.Column("summary", sa.Text, nullable=True),
        sa.Column("category", sa.String, nullable=False),
        sa.Column("published_at", sa.DateTime, nullable=True),
        sa.Column("scraped_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_feed_items_source_id", "feed_items", ["source_id"])
    op.create_index("ix_feed_items_scraped_at", "feed_items", ["scraped_at"])

    op.create_table(
        "user_feedback",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("item_id", sa.Integer, sa.ForeignKey("feed_items.id"), nullable=False),
        sa.Column("rating", sa.String, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_user_feedback_item_id", "user_feedback", ["item_id"])


def downgrade() -> None:
    op.drop_table("user_feedback")
    op.drop_table("feed_items")
    op.drop_table("sources")
