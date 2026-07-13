from __future__ import annotations

from collections import defaultdict
from statistics import mean


class MetricsRegistry:
    def __init__(self) -> None:
        self.request_durations: list[float] = []
        self.counters: dict[str, int] = defaultdict(int)

    def record_request(self, duration_ms: float) -> None:
        self.request_durations.append(duration_ms)

    def increment(self, metric_name: str) -> None:
        self.counters[metric_name] += 1

    def snapshot(self) -> dict:
        return {
            "request_count": len(self.request_durations),
            "average_response_time_ms": round(mean(self.request_durations), 2) if self.request_durations else 0.0,
            "approvals": self.counters["approvals"],
            "rejections": self.counters["rejections"],
            "integration_errors": self.counters["integration_errors"],
        }

