"""Versioned JSONL evaluation dataset loading and validation."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class EvaluationSample:
    """One golden expected/predicted record for an evaluation suite."""

    id: str
    expected: dict[str, Any]
    actual: dict[str, Any]
    metadata: dict[str, Any]


class Dataset:
    """Named immutable collection of evaluation samples."""

    def __init__(self, name: str, samples: list[EvaluationSample]) -> None:
        self.name, self.samples = name, samples


def load_jsonl(path: Path) -> Dataset:
    """Load a JSON Lines golden dataset and fail fast on invalid records."""
    samples = []
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue
        record = json.loads(line)
        if "id" not in record or "expected" not in record or "actual" not in record:
            raise ValueError(f"Invalid evaluation record at line {line_number}.")
        samples.append(
            EvaluationSample(
                str(record["id"]),
                dict(record["expected"]),
                dict(record["actual"]),
                dict(record.get("metadata", {})),
            )
        )
    return Dataset(path.stem, samples)
