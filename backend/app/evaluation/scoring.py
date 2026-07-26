"""Vision and agent quality scorers."""

from typing import Any

from app.evaluation.datasets import Dataset
from app.evaluation.metrics import classification_metrics, token_f1


def score_classification(dataset: Dataset, field: str = "label") -> dict[str, Any]:
    """Score face, liveness, gesture, or other categorical predictions."""
    result = classification_metrics(
        [str(item.expected[field]) for item in dataset.samples],
        [str(item.actual[field]) for item in dataset.samples],
    )
    return {
        "accuracy": result.accuracy,
        "precision": result.precision,
        "recall": result.recall,
        "confusion_matrix": result.confusion_matrix,
        "samples": len(dataset.samples),
    }


def score_ocr(dataset: Dataset) -> dict[str, Any]:
    """Score OCR by average token F1 against golden transcriptions."""
    scores = [
        token_f1(str(item.expected.get("text", "")), str(item.actual.get("text", "")))
        for item in dataset.samples
    ]
    return {
        "token_f1": sum(scores) / len(scores) if scores else 0.0,
        "samples": len(scores),
    }


def score_detection(dataset: Dataset) -> dict[str, Any]:
    """Score object labels as precision/recall using one-to-one golden detections."""
    expected = [str(item.expected.get("class", "")) for item in dataset.samples]
    actual = [str(item.actual.get("class", "")) for item in dataset.samples]
    result = classification_metrics(expected, actual)
    return {
        "precision": result.precision,
        "recall": result.recall,
        "accuracy": result.accuracy,
        "confusion_matrix": result.confusion_matrix,
        "samples": len(dataset.samples),
    }


def score_agent(dataset: Dataset) -> dict[str, Any]:
    """Measure completion, planning, tool selection, reflection, and retry quality."""
    samples = dataset.samples
    completed = [bool(item.actual.get("completed")) for item in samples]
    planning = [float(item.actual.get("planning_score", 0.0)) for item in samples]
    tools = [item.expected.get("tool") == item.actual.get("tool") for item in samples]
    reflection = [
        bool(item.actual.get("reflection_recovered", False))
        for item in samples
        if item.actual.get("failed_initially")
    ]
    retries = [int(item.actual.get("retries", 0)) for item in samples]
    return {
        "task_completion_rate": sum(completed) / len(completed) if completed else 0.0,
        "planning_quality": sum(planning) / len(planning) if planning else 0.0,
        "tool_selection_accuracy": sum(tools) / len(tools) if tools else 0.0,
        "reflection_effectiveness": (
            sum(reflection) / len(reflection) if reflection else 1.0
        ),
        "retry_frequency": sum(retries) / len(retries) if retries else 0.0,
        "samples": len(samples),
    }
