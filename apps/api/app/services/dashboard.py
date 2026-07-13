from __future__ import annotations

from statistics import mean

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.models.enums import ApprovalStepStatus, IntegrationStatus, PurchaseRequestStatus, UserRole
from app.models.integration_event import IntegrationEvent
from app.models.purchase_request import PurchaseRequest
from app.models.user import User


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def summary(self, actor: User) -> dict:
        request_scope = [PurchaseRequest.requester_id == actor.id] if actor.role == UserRole.REQUESTER else []
        pending_result = await self.session.execute(
            select(func.count(), func.coalesce(func.sum(PurchaseRequest.total_amount), 0))
            .where(PurchaseRequest.status.in_([PurchaseRequestStatus.PENDING_MANAGER, PurchaseRequestStatus.PENDING_FINANCE]), *request_scope)
        )
        pending_count, pending_amount = pending_result.one()
        approved_requests = await self.session.scalar(
            select(func.count()).select_from(PurchaseRequest).where(PurchaseRequest.status == PurchaseRequestStatus.COMPLETED, *request_scope)
        )
        rejected_requests = await self.session.scalar(
            select(func.count()).select_from(PurchaseRequest).where(PurchaseRequest.status == PurchaseRequestStatus.REJECTED, *request_scope)
        )
        integration_failures = await self.session.scalar(
            select(func.count()).select_from(IntegrationEvent).where(IntegrationEvent.status == IntegrationStatus.FAILED)
        )
        durations_result = await self.session.execute(
            select(PurchaseRequest.created_at, PurchaseRequest.updated_at).where(PurchaseRequest.status == PurchaseRequestStatus.COMPLETED, *request_scope)
        )
        durations = [(updated_at - created_at).total_seconds() / 3600 for created_at, updated_at in durations_result.all()]
        return {
            "pending_requests": pending_count or 0,
            "pending_amount": float(pending_amount or 0),
            "approved_requests": approved_requests or 0,
            "rejected_requests": rejected_requests or 0,
            "average_approval_hours": round(mean(durations), 2) if durations else 0.0,
            "integration_failures": integration_failures or 0,
        }

    async def approval_metrics(self) -> list[dict]:
        result = await self.session.execute(
            select(PurchaseRequest.status, func.count())
            .where(PurchaseRequest.status.in_([PurchaseRequestStatus.COMPLETED, PurchaseRequestStatus.REJECTED]))
            .group_by(PurchaseRequest.status)
        )
        counts = {status: total for status, total in result.all()}
        return [
            {"label": "Approved", "approved": counts.get(PurchaseRequestStatus.COMPLETED, 0), "rejected": 0},
            {"label": "Rejected", "approved": 0, "rejected": counts.get(PurchaseRequestStatus.REJECTED, 0)},
        ]

    async def spend_by_department(self, actor: User) -> list[dict]:
        query = (
            select(PurchaseRequest.department, func.coalesce(func.sum(PurchaseRequest.total_amount), 0))
            .where(PurchaseRequest.status.in_([PurchaseRequestStatus.APPROVED, PurchaseRequestStatus.COMPLETED]))
            .group_by(PurchaseRequest.department)
            .order_by(func.sum(PurchaseRequest.total_amount).desc())
        )
        if actor.role == UserRole.REQUESTER:
            query = query.where(PurchaseRequest.requester_id == actor.id)
        result = await self.session.execute(query)
        return [{"department": department, "amount": float(amount)} for department, amount in result.all()]

    async def recent_activity(self, actor: User) -> list[dict]:
        query = (
            select(AuditLog, User.name)
            .join(User, User.id == AuditLog.user_id)
            .order_by(AuditLog.created_at.desc())
            .limit(10)
        )
        if actor.role == UserRole.REQUESTER:
            query = query.where(AuditLog.user_id == actor.id)
        result = await self.session.execute(query)
        return [
            {
                "id": audit_log.id,
                "action": audit_log.action,
                "entity_type": audit_log.entity_type,
                "entity_id": audit_log.entity_id,
                "actor_name": actor_name,
                "created_at": audit_log.created_at,
            }
            for audit_log, actor_name in result.all()
        ]

