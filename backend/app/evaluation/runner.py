"""Evaluation suite runner, regression gates, and in-memory report registry."""

import time
from pathlib import Path
from typing import Any

from app.evaluation.datasets import Dataset, load_jsonl
from app.evaluation.metrics import EVALUATION_DURATION, EVALUATION_SCORE
from app.evaluation.reports import html_report, markdown_report
from app.evaluation.scoring import (
    score_agent,
    score_classification,
    score_detection,
    score_ocr,
)


class EvaluationRunner:
    """Run named golden datasets and retain latest report data for API retrieval."""

    def __init__(self) -> None:
        self._reports: dict[str, dict[str, Any]] = {}

    def run_dataset(self, suite: str, dataset: Dataset) -> dict[str, Any]:
        """Score a suite and publish its primary metrics to Prometheus."""
        started = time.perf_counter()
        if suite in {"face", "liveness", "gesture"}:
            results = score_classification(dataset)
        elif suite == "ocr":
            results = score_ocr(dataset)
        elif suite == "object_detection":
            results = score_detection(dataset)
        elif suite == "agent":
            results = score_agent(dataset)
        else:
            raise ValueError(f"Unsupported evaluation suite: {suite}")
        results["suite"] = suite
        results["duration_seconds"] = time.perf_counter() - started
        for metric, value in results.items():
            if isinstance(value, (int, float)):
                EVALUATION_SCORE.labels(suite, metric).set(value)
        EVALUATION_DURATION.labels(suite).observe(results["duration_seconds"])
        self._reports[suite] = results
        return results

    def run_path(self, suite: str, path: Path) -> dict[str, Any]:
        """Load and evaluate a versioned JSONL dataset."""
        return self.run_dataset(suite, load_jsonl(path))

    def regression(
        self, suite: str, baseline: dict[str, Any], threshold: float = 0.02
    ) -> dict[str, Any]:
        """Compare latest metrics to a baseline and flag meaningful regression."""
        current = self._reports[suite]
        regressions = {
            key: current[key] - value
            for key, value in baseline.items()
            if isinstance(value, (int, float))
            and isinstance(current.get(key), (int, float))
            and current[key] < value - threshold
        }
        return {"suite": suite, "passed": not regressions, "regressions": regressions}

    def report(self, suite: str, format: str = "json") -> str | dict[str, Any]:
        """Return the latest suite report in JSON, Markdown, or HTML."""
        result = self._reports.get(suite)
        if result is None:
            raise KeyError(suite)
        if format == "markdown":
            return markdown_report(suite, result)
        if format == "html":
            return html_report(suite, result)
        return result


evaluation_runner = EvaluationRunner()
