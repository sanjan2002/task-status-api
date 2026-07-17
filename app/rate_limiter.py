"""
Simple in-memory sliding-window rate limiter, keyed by client IP.

A production deployment on GCP would back this with Cloud Memorystore (Redis)
so limits are shared across multiple Cloud Run instances — noted here
deliberately as a known limitation, not an oversight.
"""

import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque] = defaultdict(deque)

    def allow(self, client_id: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds
        hits = self._hits[client_id]

        while hits and hits[0] < window_start:
            hits.popleft()

        if len(hits) >= self.max_requests:
            return False

        hits.append(now)
        return True
