from __future__ import annotations

from collections import defaultdict
from collections.abc import Awaitable, Callable
import inspect

from app.services.realtime import RealtimeHub

EventHandler = Callable[[dict], Awaitable[None] | None]


class LocalMessageBus:
    def __init__(self, hub: RealtimeHub) -> None:
        self.hub = hub
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    async def publish(self, topic: str, payload: dict) -> None:
        await self.hub.publish(topic, payload)
        for handler in self._handlers[topic]:
            result = handler(payload)
            if inspect.isawaitable(result):
                await result

    async def subscribe(self, topic: str, handler: EventHandler) -> None:
        self._handlers[topic].append(handler)


class AzureServiceBusAdapter(LocalMessageBus):
    def __init__(self, hub: RealtimeHub, namespace: str) -> None:
        super().__init__(hub)
        self.namespace = namespace

