"""Markdown and HTML evaluation report generation."""

import html
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def markdown_report(name: str, results: dict[str, Any]) -> str:
    """Render a readable Markdown report from nested metric results."""
    lines = [
        f"# Evaluation Report: {name}",
        "",
        f"Generated: {datetime.now(UTC).isoformat()}",
        "",
        "| Metric | Value |",
        "| --- | --- |",
    ]
    for key, value in results.items():
        if not isinstance(value, (dict, list)):
            lines.append(f"| {key} | {value} |")
    lines.extend(
        [
            "",
            "## Raw Results",
            "",
            "```json",
            json.dumps(results, indent=2, sort_keys=True),
            "```",
        ]
    )
    return "\n".join(lines)


def html_report(name: str, results: dict[str, Any]) -> str:
    """Render a self-contained HTML report suitable for CI artifacts."""
    rows = "".join(
        f"<tr><td>{html.escape(key)}</td><td>{html.escape(str(value))}</td></tr>"
        for key, value in results.items()
        if not isinstance(value, (dict, list))
    )
    return f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(name)}</title><style>body{{font-family:system-ui;margin:2rem}}table{{border-collapse:collapse}}td,th{{border:1px solid #ddd;padding:.5rem}}pre{{background:#f5f5f5;padding:1rem}}</style></head><body><h1>{html.escape(name)}</h1><table><tr><th>Metric</th><th>Value</th></tr>{rows}</table><h2>Raw Results</h2><pre>{html.escape(json.dumps(results, indent=2, sort_keys=True))}</pre></body></html>"


def write_reports(
    directory: Path, name: str, results: dict[str, Any]
) -> tuple[Path, Path]:
    """Persist Markdown and HTML reports and return their paths."""
    directory.mkdir(parents=True, exist_ok=True)
    markdown_path, html_path = directory / f"{name}.md", directory / f"{name}.html"
    markdown_path.write_text(markdown_report(name, results), encoding="utf-8")
    html_path.write_text(html_report(name, results), encoding="utf-8")
    return markdown_path, html_path
