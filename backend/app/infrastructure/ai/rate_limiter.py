"""Simple in-memory rate limiter for AI endpoints."""

from __future__ import annotations

import time
from collections import defaultdict, deque


class AIRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int = 60) -> None:
        self._max_requests = max_requests
        self._window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, user_id: str) -> bool:
        now = time.time()
        bucket = self._hits[user_id]

        while bucket and now - bucket[0] > self._window:
            bucket.popleft()

        if len(bucket) >= self._max_requests:
            return False

        bucket.append(now)
        return True
