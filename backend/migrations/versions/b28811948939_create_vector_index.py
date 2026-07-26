"""create vector index

Revision ID: b28811948939
Revises: 4be7d0348878
Create Date: 2026-07-26 07:45:06.743355

"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "b28811948939"
down_revision: Union[str, Sequence[str], None] = "c6471450a914"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():

    op.execute(
        """

        CREATE INDEX IF NOT EXISTS face_embedding_hnsw

        ON face_embeddings

        USING hnsw (embedding vector_cosine_ops);

    """
    )


def downgrade():

    op.execute(
        """

        DROP INDEX IF EXISTS face_embedding_hnsw;

    """
    )
