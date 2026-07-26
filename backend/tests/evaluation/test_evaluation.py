"""Tests for evaluation scoring, regression, reports, and benchmarks."""

import asyncio

from app.evaluation.benchmarks import benchmark_async, fps
from app.evaluation.datasets import Dataset, EvaluationSample
from app.evaluation.reports import html_report, markdown_report
from app.evaluation.runner import EvaluationRunner
from app.evaluation.scoring import score_agent, score_classification, score_ocr


def test_classification_scoring_includes_confusion_matrix() -> None:
    dataset = Dataset(
        "face",
        [
            EvaluationSample("1", {"label": "alice"}, {"label": "alice"}, {}),
            EvaluationSample("2", {"label": "bob"}, {"label": "alice"}, {}),
        ],
    )
    result = score_classification(dataset)
    assert result["accuracy"] == 0.5
    assert result["confusion_matrix"]["bob"]["alice"] == 1


def test_ocr_and_agent_scoring() -> None:
    ocr = Dataset(
        "ocr", [EvaluationSample("1", {"text": "total 12"}, {"text": "total 12"}, {})]
    )
    agent = Dataset(
        "agent",
        [
            EvaluationSample(
                "1",
                {"tool": "search"},
                {
                    "completed": True,
                    "planning_score": 1,
                    "tool": "search",
                    "retries": 0,
                },
                {},
            )
        ],
    )
    assert score_ocr(ocr)["token_f1"] == 1.0
    assert score_agent(agent)["task_completion_rate"] == 1.0


def test_runner_regression_and_reports() -> None:
    runner = EvaluationRunner()
    result = runner.run_dataset(
        "gesture",
        Dataset(
            "gesture", [EvaluationSample("1", {"label": "palm"}, {"label": "palm"}, {})]
        ),
    )
    assert runner.regression("gesture", {"accuracy": 0.9})["passed"]
    assert "Evaluation Report" in markdown_report("gesture", result)
    assert "<html>" in html_report("gesture", result)


def test_async_benchmark_and_fps() -> None:
    async def operation() -> None:
        return None

    result = asyncio.run(benchmark_async(operation, iterations=2))
    assert result["latency_p50_ms"] >= 0
    assert fps(30, 2) == 15
