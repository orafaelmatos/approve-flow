from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppError
from app.integrations.azure import ApplicationInsightsAdapter
from app.integrations.sap import SAPConnector
from app.messaging.bus import LocalMessageBus
from app.models.approval_step import ApprovalStep
from app.models.enums import ApprovalStepStatus, PurchaseRequestStatus, UserRole
from app.models.purchase_request import PurchaseRequest
from app.models.user import User
from app.observability.metrics import MetricsRegistry
from app.services.audit import create_audit_log
from app.services.integrations import IntegrationService
from app.services.purchase_requests import PurchaseRequestService


class ApprovalService:
    def __init__(
        self,
        session: AsyncSession,
        message_bus: LocalMessageBus,
        sap_connector: SAPConnector,
        insights: ApplicationInsightsAdapter,
        metrics: MetricsRegistry,
    ) -> None:
        self.session = session
        self.message_bus = message_bus
        self.sap_connector = sap_connector
        self.insights = insights
        self.metrics = metrics
        self.integration_service = IntegrationService(session, message_bus, sap_connector, insights, metrics)
        self.request_service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)

    async def list_pending(self, actor: User) -> list[PurchaseRequest]:
        if actor.role not in {UserRole.APPROVER, UserRole.FINANCE, UserRole.ADMIN}:
            raise AppError(403, "Only approvers can access the approval queue.")
        result = await self.session.execute(
            select(PurchaseRequest)
            .join(ApprovalStep)
            .where(ApprovalStep.approver_id == actor.id, ApprovalStep.status == ApprovalStepStatus.PENDING)
            .options(
                selectinload(PurchaseRequest.requester),
                selectinload(PurchaseRequest.items),
                selectinload(PurchaseRequest.approval_steps).selectinload(ApprovalStep.approver),
            )
            .order_by(PurchaseRequest.created_at.desc())
        )
        return result.scalars().unique().all()

    async def list_history(self, actor: User) -> list[ApprovalStep]:
        query = select(ApprovalStep).options(
            selectinload(ApprovalStep.approver),
            selectinload(ApprovalStep.purchase_request).selectinload(PurchaseRequest.requester),
        )
        if actor.role != UserRole.ADMIN:
            query = query.where(ApprovalStep.approver_id == actor.id)
        query = query.where(ApprovalStep.status.in_([ApprovalStepStatus.APPROVED, ApprovalStepStatus.REJECTED]))
        result = await self.session.execute(query.order_by(ApprovalStep.decided_at.desc()))
        return result.scalars().all()

    async def approve(self, request_id: str, actor: User, comment: str) -> PurchaseRequest:
        purchase_request, step = await self._load_pending_step(request_id, actor)
        previous_state = self.request_service.serialize_request(purchase_request)
        step.status = ApprovalStepStatus.APPROVED
        step.comment = comment
        step.decided_at = datetime.now(UTC)
        self.metrics.increment("approvals")
        next_step = next((item for item in purchase_request.approval_steps if item.approval_level == step.approval_level + 1), None)
        if next_step:
            next_step.status = ApprovalStepStatus.PENDING
            purchase_request.current_approval_level = next_step.approval_level
            purchase_request.status = (
                PurchaseRequestStatus.PENDING_MANAGER
                if next_step.approver.role == UserRole.APPROVER
                else PurchaseRequestStatus.PENDING_FINANCE
            )
            await self.message_bus.publish(
                "approval.requested",
                {
                    "request_id": purchase_request.id,
                    "current_level": purchase_request.current_approval_level,
                    "approver_id": next_step.approver_id,
                    "status": purchase_request.status,
                },
            )
        else:
            purchase_request.status = PurchaseRequestStatus.APPROVED
            await self.message_bus.publish(
                "purchase_request.approved",
                {"request_id": purchase_request.id, "status": purchase_request.status},
            )
            await self.integration_service.send_approval_result(purchase_request, "approved")
        await self.session.flush()
        await create_audit_log(
            self.session,
            actor,
            "purchase_request",
            purchase_request.id,
            "approved",
            previous_state,
            self.request_service.serialize_request(purchase_request),
            metadata={"approval_level": step.approval_level, "comment": comment},
        )
        await self.insights.track_event("purchase_request.approved", {"request_id": purchase_request.id, "level": step.approval_level})
        return await self.request_service.get_request(purchase_request.id, actor if actor.role != UserRole.REQUESTER else actor)

    async def reject(self, request_id: str, actor: User, comment: str) -> PurchaseRequest:
        purchase_request, step = await self._load_pending_step(request_id, actor)
        previous_state = self.request_service.serialize_request(purchase_request)
        step.status = ApprovalStepStatus.REJECTED
        step.comment = comment
        step.decided_at = datetime.now(UTC)
        purchase_request.status = PurchaseRequestStatus.REJECTED
        self.metrics.increment("rejections")
        await self.session.flush()
        await create_audit_log(
            self.session,
            actor,
            "purchase_request",
            purchase_request.id,
            "rejected",
            previous_state,
            self.request_service.serialize_request(purchase_request),
            metadata={"approval_level": step.approval_level, "comment": comment},
        )
        await self.message_bus.publish(
            "purchase_request.rejected",
            {"request_id": purchase_request.id, "status": purchase_request.status, "comment": comment},
        )
        await self.insights.track_event("purchase_request.rejected", {"request_id": purchase_request.id, "level": step.approval_level})
        return await self.request_service.get_request(purchase_request.id, actor if actor.role != UserRole.REQUESTER else actor)

    async def _load_pending_step(self, request_id: str, actor: User) -> tuple[PurchaseRequest, ApprovalStep]:
        result = await self.session.execute(
            select(PurchaseRequest)
            .where(PurchaseRequest.id == request_id)
            .options(
                selectinload(PurchaseRequest.requester),
                selectinload(PurchaseRequest.items),
                selectinload(PurchaseRequest.approval_steps).selectinload(ApprovalStep.approver),
            )
        )
        purchase_request = result.scalar_one_or_none()
        if purchase_request is None:
            raise AppError(404, "Purchase request not found.")
        step = next(
            (
                approval_step
                for approval_step in purchase_request.approval_steps
                if approval_step.approver_id == actor.id and approval_step.status == ApprovalStepStatus.PENDING
            ),
            None,
        )
        if step is None:
            raise AppError(403, "There is no pending approval step assigned to you.")
        return purchase_request, step

