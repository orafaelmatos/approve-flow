from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends

from app.api.deps import get_db, get_metrics
from app.observability.metrics import MetricsRegistry

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@router.get("/readiness")
async def readiness(session: AsyncSession = Depends(get_db)) -> dict:
    await session.execute(text("SELECT 1"))
    return {"status": "ready", "database": "ok"}


@router.get("/metrics")
async def metrics(metrics_registry: MetricsRegistry = Depends(get_metrics)) -> dict:
    return metrics_registry.snapshot()

