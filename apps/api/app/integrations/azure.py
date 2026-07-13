from __future__ import annotations

import logging
import os

logger = logging.getLogger(__name__)


class MockKeyVaultAdapter:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url

    async def get_secret(self, name: str) -> str | None:
        return os.getenv(name.upper())


class ApplicationInsightsAdapter:
    def __init__(self, connection_string: str | None) -> None:
        self.connection_string = connection_string

    async def track_event(self, name: str, properties: dict | None = None) -> None:
        logger.info("application_insights_event", extra={"event_name": name, "properties": properties or {}})

    async def track_exception(self, name: str, error: str, properties: dict | None = None) -> None:
        logger.error("application_insights_exception", extra={"event_name": name, "error": error, "properties": properties or {}})

