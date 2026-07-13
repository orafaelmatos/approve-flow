from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.database import configure_database, dispose_database, init_schema
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, correlation_id_ctx, trace_id_ctx
from app.core.rate_limit import InMemoryRateLimiter
from app.integrations.azure import ApplicationInsightsAdapter, MockKeyVaultAdapter
from app.integrations.sap import MockSAPConnector, RESTSAPConnector
from app.messaging.bus import AzureServiceBusAdapter, LocalMessageBus
from app.observability.metrics import MetricsRegistry
from app.seed import seed_demo_data
from app.services.realtime import RealtimeHub

logger = logging.getLogger(__name__)

settings = get_settings()
configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_database(settings.database_url)
    if settings.auto_create_schema:
        await init_schema()
    realtime_hub = RealtimeHub()
    message_bus: LocalMessageBus | AzureServiceBusAdapter
    message_bus = AzureServiceBusAdapter(realtime_hub, settings.azure_service_bus_namespace)
    if settings.environment == "development":
        message_bus = LocalMessageBus(realtime_hub)
    app.state.realtime_hub = realtime_hub
    app.state.message_bus = message_bus
    app.state.metrics = MetricsRegistry()
    app.state.key_vault = MockKeyVaultAdapter(settings.azure_key_vault_url)
    app.state.insights = ApplicationInsightsAdapter(settings.app_insights_connection_string)
    app.state.sap_connector = MockSAPConnector() if settings.sap_mode == "mock" else RESTSAPConnector(settings.sap_base_url)
    if settings.seed_demo_data:
        from app.core.database import session_factory

        if session_factory is not None:
            async with session_factory() as session:
                await seed_demo_data(session)
                await session.commit()
    yield
    await dispose_database()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        swagger_ui_parameters={"persistAuthorization": True},
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    rate_limiter = InMemoryRateLimiter(settings.rate_limit_per_minute)

    @app.middleware("http")
    async def observability_middleware(request: Request, call_next):
        correlation_id = request.headers.get("x-correlation-id", str(uuid4()))
        trace_id = request.headers.get("x-trace-id", correlation_id)
        correlation_id_ctx.set(correlation_id)
        trace_id_ctx.set(trace_id)
        if request.url.path.startswith(settings.api_prefix) and not request.url.path.endswith(("/health", "/readiness")):
            await rate_limiter(request)
        started_at = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
        app.state.metrics.record_request(duration_ms)
        response.headers["x-correlation-id"] = correlation_id
        logger.info(
            "request_completed",
            extra={
                "path": request.url.path,
                "method": request.method,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        return response

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()

