#!/usr/bin/env python3
"""Load test Smart Virtual Classroom API endpoints.

Usage:
    python scripts/load_test_api.py --base-url http://localhost:8000 --token dev-token

Requires a running API server. Uses asyncio + httpx (install from backend venv).
"""

from __future__ import annotations

import argparse
import asyncio
import statistics
import sys
import time
from dataclasses import dataclass, field

try:
    import httpx
except ImportError:
    print("Install httpx: pip install httpx", file=sys.stderr)
    sys.exit(1)


@dataclass
class LoadTestResult:
    name: str
    requests: int = 0
    failures: int = 0
    latencies_ms: list[float] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        if self.requests == 0:
            return 0.0
        return (self.requests - self.failures) / self.requests * 100

    def summary(self) -> str:
        if not self.latencies_ms:
            return f"{self.name}: no successful requests ({self.failures} failures)"
        return (
            f"{self.name}: {self.requests} req, {self.success_rate:.1f}% ok, "
            f"p50={statistics.median(self.latencies_ms):.0f}ms, "
            f"p95={_percentile(self.latencies_ms, 95):.0f}ms, "
            f"max={max(self.latencies_ms):.0f}ms"
        )


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = int(len(ordered) * pct / 100) - 1
    return ordered[max(0, min(idx, len(ordered) - 1))]


async def hammer(
    client: httpx.AsyncClient,
    method: str,
    path: str,
    *,
    json_body: dict | None = None,
    count: int = 50,
    concurrency: int = 10,
) -> LoadTestResult:
    result = LoadTestResult(name=f"{method} {path}")
    sem = asyncio.Semaphore(concurrency)

    async def one_request():
        async with sem:
            start = time.perf_counter()
            try:
                if method == "GET":
                    resp = await client.get(path)
                else:
                    resp = await client.post(path, json=json_body)
                elapsed_ms = (time.perf_counter() - start) * 1000
                result.requests += 1
                if resp.status_code >= 400:
                    result.failures += 1
                else:
                    result.latencies_ms.append(elapsed_ms)
            except Exception:
                result.requests += 1
                result.failures += 1

    await asyncio.gather(*(one_request() for _ in range(count)))
    return result


async def run_load_test(base_url: str, token: str, users: int) -> list[LoadTestResult]:
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    results: list[LoadTestResult] = []

    async with httpx.AsyncClient(base_url=base_url, headers=headers, timeout=30.0) as client:
        results.append(await hammer(client, "GET", "/health", count=users, concurrency=20))
        results.append(await hammer(client, "GET", "/api/v1/courses", count=users, concurrency=15))
        results.append(await hammer(client, "GET", "/api/v1/analytics/overview", count=users, concurrency=10))
        results.append(
            await hammer(
                client,
                "POST",
                "/api/v1/ai/chat",
                json_body={
                    "message": "What is a binary search tree?",
                    "context": {"course_code": "CS301", "scene_id": "tech_lab"},
                },
                count=max(users // 2, 10),
                concurrency=5,
            )
        )
        results.append(
            await hammer(
                client,
                "POST",
                "/api/v1/sessions",
                json_body={"course_code": "CS301", "scene_id": "tech_lab", "platform": "desktop"},
                count=max(users // 4, 5),
                concurrency=3,
            )
        )

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Load test Smart Virtual Classroom API")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--token", default="dev-token")
    parser.add_argument("--users", type=int, default=50, help="Requests per endpoint tier")
    args = parser.parse_args()

    print(f"Load test → {args.base_url} ({args.users} requests/tier)")
    print("-" * 60)

    results = asyncio.run(run_load_test(args.base_url.rstrip("/"), args.token, args.users))

    for result in results:
        print(result.summary())

    total_failures = sum(r.failures for r in results)
    print("-" * 60)
    if total_failures > 0:
        print(f"Completed with {total_failures} failures")
        return 1
    print("All load test tiers passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
