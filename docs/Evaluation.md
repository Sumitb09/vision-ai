# Evaluation Framework

Evaluation uses versioned JSONL golden records with `id`, `expected`, `actual`, and
optional metadata. Categorical suites (face recognition, liveness, gesture, object
detection) report accuracy, macro precision/recall, and confusion matrices. OCR uses
token F1. Agent suites report task completion, planning quality, tool-selection
accuracy, reflection recovery effectiveness, and retry frequency.

Run suites through `POST /api/v1/evaluation/run`; retrieve JSON, Markdown, or HTML
reports through `/api/v1/evaluation/report`, and current suite data through
`/api/v1/evaluation/metrics`. Numeric results are also exposed in Prometheus as
`atlas_evaluation_score` and `atlas_evaluation_duration_seconds`.

For regression testing, preserve a baseline report for each versioned dataset and
call `EvaluationRunner.regression`; it flags metric reductions larger than the chosen
threshold. Benchmark async API/WebSocket operations with `benchmark_async` and
`websocket_latency`, tracking p50/p95 latency, throughput, CPU, memory, and GPU
memory where available. Start tuning with model lazy loading, bounded queues,
connection pooling, image-size limits, and worker concurrency before lowering model
quality thresholds.
