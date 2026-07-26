"""Evaluation metric primitives and Prometheus instrumentation."""

from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from prometheus_client import Gauge, Histogram

EVALUATION_SCORE = Gauge(
    "atlas_evaluation_score", "Latest evaluation score", ["suite", "metric"]
)
EVALUATION_DURATION = Histogram(
    "atlas_evaluation_duration_seconds", "Evaluation suite runtime", ["suite"]
)


@dataclass(frozen=True)
class ClassificationMetrics:
    """Accuracy, precision, recall, and confusion matrix for categorical outputs."""

    accuracy: float
    precision: float
    recall: float
    confusion_matrix: dict[str, dict[str, int]]


def classification_metrics(
    expected: Iterable[str], actual: Iterable[str]
) -> ClassificationMetrics:
    """Compute macro precision/recall and a labeled confusion matrix."""
    pairs = list(zip(expected, actual, strict=True))
    labels = sorted({value for pair in pairs for value in pair})
    matrix = {label: {candidate: 0 for candidate in labels} for label in labels}
    for truth, prediction in pairs:
        matrix[truth][prediction] += 1
    accuracy = (
        sum(truth == prediction for truth, prediction in pairs) / len(pairs)
        if pairs
        else 0.0
    )
    precisions, recalls = [], []
    for label in labels:
        true_positive = matrix[label][label]
        false_positive = sum(matrix[truth][label] for truth in labels if truth != label)
        false_negative = sum(
            matrix[label][prediction] for prediction in labels if prediction != label
        )
        precisions.append(
            true_positive / (true_positive + false_positive)
            if true_positive + false_positive
            else 0.0
        )
        recalls.append(
            true_positive / (true_positive + false_negative)
            if true_positive + false_negative
            else 0.0
        )
    return ClassificationMetrics(
        accuracy,
        sum(precisions) / len(precisions) if precisions else 0.0,
        sum(recalls) / len(recalls) if recalls else 0.0,
        matrix,
    )


def token_f1(expected: str, actual: str) -> float:
    """Compute whitespace-token F1, used for OCR and document text accuracy."""
    expected_tokens, actual_tokens = Counter(expected.lower().split()), Counter(
        actual.lower().split()
    )
    overlap = sum((expected_tokens & actual_tokens).values())
    if not expected_tokens or not actual_tokens:
        return float(expected_tokens == actual_tokens)
    precision, recall = overlap / sum(actual_tokens.values()), overlap / sum(
        expected_tokens.values()
    )
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0
