"""Authenticated evaluation framework HTTP APIs."""

from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.evaluation.datasets import Dataset, EvaluationSample
from app.evaluation.runner import evaluation_runner
from app.services.auth.jwt import CurrentUser

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])


class EvaluationSampleRequest(BaseModel):
    """JSON API representation of one golden evaluation record."""

    id: str
    expected: dict[str, Any]
    actual: dict[str, Any]
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluationRunRequest(BaseModel):
    """A complete evaluation suite execution request."""

    suite: str = Field(pattern="^(face|liveness|gesture|ocr|object_detection|agent)$")
    samples: list[EvaluationSampleRequest] = Field(min_length=1, max_length=100_000)


@router.post("/run")
async def run(request: EvaluationRunRequest, _: CurrentUser) -> dict[str, Any]:
    """Run a golden suite and publish results as evaluation metrics."""
    dataset = Dataset(
        request.suite,
        [
            EvaluationSample(item.id, item.expected, item.actual, item.metadata)
            for item in request.samples
        ],
    )
    return evaluation_runner.run_dataset(request.suite, dataset)


@router.get("/report")
async def report(
    suite: str,
    _: CurrentUser,
    format: str = Query(default="json", pattern="^(json|markdown|html)$"),
) -> Any:
    """Return the latest evaluation report in JSON, Markdown, or HTML."""
    try:
        return evaluation_runner.report(suite, format)
    except KeyError as exc:
        raise HTTPException(
            status_code=404, detail="No evaluation report for suite."
        ) from exc


@router.get("/metrics")
async def metrics(suite: str, _: CurrentUser) -> dict[str, Any]:
    """Return the JSON metrics payload for the latest suite run."""
    try:
        result = evaluation_runner.report(suite, "json")
    except KeyError as exc:
        raise HTTPException(
            status_code=404, detail="No evaluation metrics for suite."
        ) from exc
    return result if isinstance(result, dict) else {"result": result}
