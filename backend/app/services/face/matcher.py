"""Embedding similarity utilities."""

import math
from collections.abc import Sequence


class FaceMatcher:
    """Perform in-memory cosine comparison when explicitly needed."""

    @staticmethod
    def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
        if len(left) != len(right) or not left:
            raise ValueError(
                "Embeddings must be non-empty and have the same dimensions."
            )
        denominator = math.sqrt(sum(v * v for v in left)) * math.sqrt(
            sum(v * v for v in right)
        )
        return (
            0.0
            if denominator == 0
            else sum(a * b for a, b in zip(left, right, strict=True)) / denominator
        )
