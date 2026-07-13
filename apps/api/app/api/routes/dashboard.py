from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.dashboard import ApprovalMetricPoint, DashboardSummary, RecentActivityItem, SpendByDepartmentPoint
from app.services.dashboard import DashboardService

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(
    session: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
):
    service = DashboardService(session)
    return DashboardSummary(**(await service.summary(current_user)))


@router.get("/approval-metrics", response_model=list[ApprovalMetricPoint])
async def approval_metrics(
    session: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)
):
    service = DashboardService(session)
    return [ApprovalMetricPoint(**item) for item in await service.approval_metrics()]


@router.get("/spend-by-department", response_model=list[SpendByDepartmentPoint])
async def spend_by_department(
    session: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
):
    service = DashboardService(session)
    return [SpendByDepartmentPoint(**item) for item in await service.spend_by_department(current_user)]


@router.get("/recent-activity", response_model=list[RecentActivityItem])
async def recent_activity(
    session: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)
):
    service = DashboardService(session)
    return [RecentActivityItem(**item) for item in await service.recent_activity(current_user)]

