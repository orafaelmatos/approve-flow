from __future__ import annotations

import asyncio
import json


class RealtimeHub:
    def __init__(self) -> None:
        self._subscribers: set[asyncio.Queue[str]] = set()

    async def publish(self, event_name: str, payload: dict) -> None:
        message = json.dumps({"event": event_name, "payload": payload}, ensure_ascii=True)
        stale: list[asyncio.Queue[str]] = []
        for subscriber in self._subscribers:
            try:
                subscriber.put_nowait(message)
            except asyncio.QueueFull:
                stale.append(subscriber)
        for subscriber in stale:
            self._subscribers.discard(subscriber)

    def subscribe(self) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
        self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[str]) -> None:
        self._subscribers.discard(queue)

