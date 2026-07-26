"""Performance and resource benchmark helpers."""

import statistics
import time
from collections.abc import Awaitable, Callable
from typing import Any

import psutil


async def benchmark_async(
    operation: Callable[[], Awaitable[Any]], iterations: int = 10
) -> dict[str, float]:
    """Measure async latency distribution, throughput, CPU, and memory use."""
    process = psutil.Process()
    memory_before, started = process.memory_info().rss, time.perf_counter()
    latencies = []
    for _ in range(iterations):
        item_started = time.perf_counter()
        await operation()
        latencies.append((time.perf_counter() - item_started) * 1000)
    elapsed = time.perf_counter() - started
    metrics = {
        "latency_p50_ms": statistics.median(latencies),
        "latency_p95_ms": sorted(latencies)[max(0, int(len(latencies) * 0.95) - 1)],
        "throughput_per_second": iterations / elapsed if elapsed else 0.0,
        "memory_delta_bytes": float(process.memory_info().rss - memory_before),
        "cpu_percent": process.cpu_percent(interval=None),
    }
    try:
        import torch

        metrics["gpu_memory_bytes"] = (
            float(torch.cuda.memory_allocated()) if torch.cuda.is_available() else 0.0
        )
    except ImportError:
        metrics["gpu_memory_bytes"] = 0.0
    return metrics


async def websocket_latency(
    send: Callable[[], Awaitable[Any]],
    receive: Callable[[], Awaitable[Any]],
    iterations: int = 10,
) -> dict[str, float]:
    """Measure round-trip WebSocket latency using supplied transport callbacks."""

    async def round_trip() -> None:
        await send()
        await receive()

    return await benchmark_async(round_trip, iterations)


def fps(frame_count: int, elapsed_seconds: float) -> float:
    """Return processed frames per second."""
    return frame_count / elapsed_seconds if elapsed_seconds > 0 else 0.0
