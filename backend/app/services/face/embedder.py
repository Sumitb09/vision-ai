"""ArcFace embedding extraction."""

from typing import Any
import numpy as np
from app.core.config import settings


class FaceEmbedder:
    """Convert InsightFace detections into validated ArcFace embeddings."""

    def extract(self, face: Any) -> list[float]:
        embedding = np.asarray(face.embedding, dtype=np.float32).reshape(-1)
        if embedding.size != settings.face_embedding_dimensions:
            raise ValueError("Face model returned an invalid embedding dimension.")
        norm = np.linalg.norm(embedding)
        if norm == 0:
            raise ValueError("Face model returned an empty embedding.")
        return (embedding / norm).astype(float).tolist()
