"""Configurable concurrent authentication endpoint load probe."""

import argparse
import asyncio
import time
import httpx


async def run(base_url: str, concurrency: int, requests: int) -> None:
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(base_url=base_url, timeout=30) as client:

        async def request() -> int:
            async with sem:
                response = await client.get("/health/live")
                return response.status_code

        started = time.perf_counter()
        statuses = await asyncio.gather(*(request() for _ in range(requests)))
    print(
        {
            "requests": requests,
            "concurrency": concurrency,
            "seconds": time.perf_counter() - started,
            "success": sum(status < 500 for status in statuses),
        }
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--requests", type=int, default=100)
    args = parser.parse_args()
    asyncio.run(run(args.url, args.concurrency, args.requests))
