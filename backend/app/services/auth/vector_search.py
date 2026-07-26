"""pgvector nearest-neighbour queries."""

from dataclasses import dataclass
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.database.models.face_embedding import FaceEmbedding


@dataclass(frozen=True)
class VectorMatch:
    embedding: FaceEmbedding
    similarity: float


def nearest_face(session: Session, embedding: list[float]) -> VectorMatch | None:
    """Return the most similar stored embedding using pgvector cosine distance."""
    distance = FaceEmbedding.embedding.cosine_distance(embedding)
    row = session.execute(
        select(FaceEmbedding, distance.label("distance"))
        .options(joinedload(FaceEmbedding.user))
        .order_by(distance)
        .limit(1)
    ).first()
    if row is None:
        return None
    face_embedding, value = row
    return VectorMatch(
        embedding=face_embedding, similarity=max(0.0, min(1.0, 1.0 - float(value)))
    )
