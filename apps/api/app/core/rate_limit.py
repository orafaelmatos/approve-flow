from __future__ import annotations

from collections import defaultdict, deque
from datetime import UTC, datetime, timedelta

from fastapi import Request

from app.core.exceptions import AppError


class InMemoryRateLimiter:
    def __init__(self, limit_per_minute: int) -> None:
        self.limit_per_minute = limit_per_minute
        self._hits: dict[str, deque[datetime]] = defaultdict(deque)

    def check(self, identity: str) -> None:
        now = datetime.now(UTC)
        cutoff = now - timedelta(minutes=1)
        bucket = self._hits[identity]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= self.limit_per_minute:
            raise AppError(429, "Rate limit exceeded.")
        bucket.append(now)

    async def __call__(self, request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        identity = request.headers.get("authorization", client_host)
        self.check(identity)

