"""Create agent memory records.

Revision ID: d9e7a12c349a
Revises: b28811948939
"""

from alembic import op
import sqlalchemy as sa

revision = "d9e7a12c349a"
down_revision = "b28811948939"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "agent_memories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("memory_key", sa.String(length=255), nullable=False),
        sa.Column("kind", sa.String(length=64), nullable=False),
        sa.Column("content", sa.JSON(), nullable=False),
        sa.Column("text_content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_agent_memories_user_id", "agent_memories", ["user_id"])
    op.create_index("ix_agent_memories_memory_key", "agent_memories", ["memory_key"])
    op.create_index("ix_agent_memories_kind", "agent_memories", ["kind"])


def downgrade() -> None:
    op.drop_table("agent_memories")
