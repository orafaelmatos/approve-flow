from __future__ import annotations

import os
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient

os.environ["API_DATABASE_URL"] = "sqlite+aiosqlite:///./test_procureflow.db"
os.environ["API_SYNC_DATABASE_URL"] = "sqlite:///./test_procureflow.db"
os.environ["API_SEED_DEMO_DATA"] = "false"

from app.core.database import configure_database, dispose_database, init_schema
from app.integrations.azure import ApplicationInsightsAdapter, MockKeyVaultAdapter
from app.integrations.sap import MockSAPConnector
from app.main import app
from app.messaging.bus import LocalMessageBus
from app.observability.metrics import MetricsRegistry
from app.services.realtime import RealtimeHub


@pytest.fixture(autouse=True)
async def cleanup_db() -> AsyncGenerator[None, None]:
    yield
    await dispose_database()
    try:
        os.remove("test_procureflow.db")
    except FileNotFoundError:
        pass


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    configure_database("sqlite+aiosqlite:///./test_procureflow.db")
    await init_schema()
    hub = RealtimeHub()
    app.state.realtime_hub = hub
    app.state.message_bus = LocalMessageBus(hub)
    app.state.metrics = MetricsRegistry()
    app.state.key_vault = MockKeyVaultAdapter("https://mock.local")
    app.state.insights = ApplicationInsightsAdapter(None)
    app.state.sap_connector = MockSAPConnector()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client
