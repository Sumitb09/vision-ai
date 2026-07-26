"""Configurable concurrent WebSocket connection latency probe."""

import argparse
import asyncio
import time
import websockets


async def one(url: str) -> float:
    started = time.perf_counter()
    async with websockets.connect(url):
        return time.perf_counter() - started


async def run(url: str, concurrency: int) -> None:
    values = await asyncio.gather(*(one(url) for _ in range(concurrency)))
    print(
        {
            "connections": concurrency,
            "average_connect_ms": sum(values) / len(values) * 1000,
        }
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--concurrency", type=int, default=10)
    args = parser.parse_args()
    asyncio.run(run(args.url, args.concurrency))
