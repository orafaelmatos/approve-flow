from __future__ import annotations

from decimal import Decimal
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppError
from app.integrations.azure import ApplicationInsightsAdapter
from app.integrations.sap import SAPConnector
from app.messaging.bus import LocalMessageBus
from app.models.approval_step import ApprovalStep
from app.models.audit_log import AuditLog
from app.models.enums import ApprovalStepStatus, PurchaseRequestStatus, UserRole
from app.models.purchase_request import PurchaseItem, PurchaseRequest
from app.models.user import User
from app.observability.metrics import MetricsRegistry
from app.schemas.purchase_request import AuditLogRead, PurchaseRequestRead
from app.schemas.purchase_request import PurchaseRequestCreate, PurchaseRequestFilterParams, PurchaseRequestUpdate
from app.services.approval_rules import ApprovalRuleService
from app.services.audit import create_audit_log
from app.services.integrations import IntegrationService


class PurchaseRequestService:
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
        self.rule_service = ApprovalRuleService(session)
        self.integration_service = IntegrationService(session, message_bus, sap_connector, insights, metrics)

    async def list_requests(self, actor: User, params: PurchaseRequestFilterParams) -> dict:
        base_query = (
            select(PurchaseRequest)
            .options(
                selectinload(PurchaseRequest.requester),
                selectinload(PurchaseRequest.items),
                selectinload(PurchaseRequest.approval_steps).selectinload(ApprovalStep.approver),
            )
            .order_by(PurchaseRequest.created_at.desc())
        )
        count_query = select(func.count()).select_from(PurchaseRequest)

        filters: list[Any] = []
        if actor.role == UserRole.REQUESTER:
            filters.append(PurchaseRequest.requester_id == actor.id)
        if params.status:
            filters.append(PurchaseRequest.status == params.status)
        if params.department:
            filters.append(PurchaseRequest.department == params.department)
        if params.priority:
            filters.append(PurchaseRequest.priority == params.priority)
        if params.min_amount is not None:
            filters.append(PurchaseRequest.total_amount >= Decimal(str(params.min_amount)))
        if params.max_amount is not None:
            filters.append(PurchaseRequest.total_amount <= Decimal(str(params.max_amount)))
        if params.search:
            term = f"%{params.search}%"
            filters.append(
                or_(
                    PurchaseRequest.external_id.ilike(term),
                    PurchaseRequest.supplier_name.ilike(term),
                    PurchaseRequest.justification.ilike(term),
                )
            )

        for filter_clause in filters:
            base_query = base_query.where(filter_clause)
            count_query = count_query.where(filter_clause)

        total = await self.session.scalar(count_query)
        offset = (params.page - 1) * params.page_size
        result = await self.session.execute(base_query.offset(offset).limit(params.page_size))
        return {"items": result.scalars().unique().all(), "total": total or 0}

    async def get_request(self, request_id: str, actor: User) -> PurchaseRequest:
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
        if actor.role == UserRole.REQUESTER and purchase_request.requester_id != actor.id:
            raise AppError(403, "You are not allowed to access this purchase request.")
        return purchase_request

    async def get_audit_logs(self, request_id: str) -> list[AuditLog]:
        result = await self.session.execute(
            select(AuditLog).where(AuditLog.entity_id == request_id).order_by(AuditLog.created_at.desc())
        )
        return result.scalars().all()

    async def create_request(self, actor: User, payload: PurchaseRequestCreate) -> PurchaseRequest:
        if actor.role not in {UserRole.REQUESTER, UserRole.ADMIN}:
            raise AppError(403, "Only requesters or admins can create purchase requests.")
        total_amount = self._calculate_total(payload.items)
        purchase_request = PurchaseRequest(
            external_id=payload.external_id,
            request_type=payload.request_type,
            requester_id=actor.id,
            department=payload.department,
            cost_center=payload.cost_center,
            supplier_name=payload.supplier_name,
            currency=payload.currency,
            total_amount=total_amount,
            priority=payload.priority,
            justification=payload.justification,
            status=PurchaseRequestStatus.DRAFT,
            attachments=payload.attachments,
        )
        purchase_request.items = [self._build_item(item) for item in payload.items]
        self.session.add(purchase_request)
        await self.session.flush()
        await create_audit_log(
            self.session,
            actor,
            "purchase_request",
            purchase_request.id,
            "created",
            None,
            self.serialize_request(purchase_request),
        )
        await self.message_bus.publish("purchase_request.created", {"request_id": purchase_request.id, "status": purchase_request.status})
        await self.insights.track_event("purchase_request.created", {"request_id": purchase_request.id})
        return await self.get_request(purchase_request.id, actor)

    async def update_request(self, request_id: str, actor: User, payload: PurchaseRequestUpdate) -> PurchaseRequest:
        purchase_request = await self.get_request(request_id, actor)
        if actor.role not in {UserRole.REQUESTER, UserRole.ADMIN}:
            raise AppError(403, "Only requesters or admins can update purchase requests.")
        if purchase_request.status not in {PurchaseRequestStatus.DRAFT, PurchaseRequestStatus.PENDING_MANAGER}:
            raise AppError(400, "Only draft or manager-pending requests can be updated.")
        if actor.role == UserRole.REQUESTER and purchase_request.requester_id != actor.id:
            raise AppError(403, "You can only update your own draft requests.")
        previous_state = self.serialize_request(purchase_request)
        for field, value in payload.model_dump(exclude_unset=True).items():
            if field == "items" and value is not None:
                purchase_request.items.clear()
                purchase_request.items.extend(self._build_item(item) for item in value)
            else:
                setattr(purchase_request, field, value)
        purchase_request.total_amount = self._calculate_total(
            [
                {
                    "quantity": float(item.quantity),
                    "unit_price": float(item.unit_price),
                    "description": item.description,
                    "material_code": item.material_code,
                }
                for item in purchase_request.items
            ]
        )
        await self.session.flush()
        await create_audit_log(
            self.session,
            actor,
            "purchase_request",
            purchase_request.id,
            "updated",
            previous_state,
            self.serialize_request(purchase_request),
        )
        return await self.get_request(purchase_request.id, actor)

    async def delete_request(self, request_id: str, actor: User) -> None:
        purchase_request = await self.get_request(request_id, actor)
        if actor.role not in {UserRole.REQUESTER, UserRole.ADMIN}:
            raise AppError(403, "Only requesters or admins can delete purchase requests.")
        if actor.role == UserRole.REQUESTER and purchase_request.requester_id != actor.id:
            raise AppError(403, "You can only delete your own purchase requests.")
        if purchase_request.status not in {PurchaseRequestStatus.DRAFT, PurchaseRequestStatus.CANCELLED}:
            raise AppError(400, "Only draft or cancelled requests can be deleted.")
        await self.session.delete(purchase_request)

    async def submit_request(self, request_id: str, actor: User) -> PurchaseRequest:
        purchase_request = await self.get_request(request_id, actor)
        if actor.role not in {UserRole.REQUESTER, UserRole.ADMIN}:
            raise AppError(403, "Only requesters or admins can submit purchase requests.")
        if actor.role == UserRole.REQUESTER and purchase_request.requester_id != actor.id:
            raise AppError(403, "You can only submit your own purchase requests.")
        if purchase_request.status != PurchaseRequestStatus.DRAFT:
            raise AppError(400, "Only draft requests can be submitted.")
        await self.rule_service.validate_cost_center(purchase_request.cost_center)
        workflow, status = await self.rule_service.determine_workflow(purchase_request.total_amount, purchase_request.department)
        purchase_request.current_approval_level = 1
        purchase_request.status = status
        purchase_request.approval_steps.clear()
        for assignee in workflow:
            purchase_request.approval_steps.append(
                ApprovalStep(
                    approver_id=assignee.user.id,
                    approval_level=assignee.level,
                    status=ApprovalStepStatus.PENDING if assignee.level == 1 else ApprovalStepStatus.WAITING,
                )
            )
        await self.session.flush()
        await create_audit_log(
            self.session,
            actor,
            "purchase_request",
            purchase_request.id,
            "submitted",
            None,
            self.serialize_request(purchase_request),
            metadata={"levels": len(workflow)},
        )
        is_critical = await self.rule_service.is_critical(purchase_request.priority)
        await self.message_bus.publish(
            "approval.requested",
            {
                "request_id": purchase_request.id,
                "current_level": purchase_request.current_approval_level,
                "status": purchase_request.status,
                "critical": is_critical,
            },
        )
        return await self.get_request(purchase_request.id, actor)

    async def cancel_request(self, request_id: str, actor: User) -> PurchaseRequest:
        purchase_request = await self.get_request(request_id, actor)
        if actor.role not in {UserRole.REQUESTER, UserRole.ADMIN}:
            raise AppError(403, "Only requesters or admins can cancel purchase requests.")
        if purchase_request.status in {PurchaseRequestStatus.APPROVED, PurchaseRequestStatus.COMPLETED, PurchaseRequestStatus.REJECTED}:
            raise AppError(400, "This request can no longer be cancelled.")
        if actor.role == UserRole.REQUESTER and purchase_request.requester_id != actor.id:
            raise AppError(403, "You can only cancel your own requests.")
        previous_state = self.serialize_request(purchase_request)
        purchase_request.status = PurchaseRequestStatus.CANCELLED
        await self.session.flush()
        await create_audit_log(
            self.session,
            actor,
            "purchase_request",
            purchase_request.id,
            "cancelled",
            previous_state,
            self.serialize_request(purchase_request),
        )
        return purchase_request

    async def import_from_sap(self, actor: User) -> list[PurchaseRequest]:
        if actor.role not in {UserRole.ADMIN, UserRole.FINANCE}:
            raise AppError(403, "Only finance or admin users can import requests from SAP.")
        requester_result = await self.session.execute(
            select(User).where(User.role == UserRole.REQUESTER, User.is_active.is_(True)).order_by(User.name)
        )
        requesters = requester_result.scalars().all()
        if not requesters:
            raise AppError(400, "No requester users are available to assign imported requests.")
        payloads = await self.sap_connector.import_purchase_requests()
        created_requests: list[PurchaseRequest] = []
        for index, payload in enumerate(payloads):
            requester = requesters[index % len(requesters)]
            total_amount = sum(Decimal(str(item["total_price"])) for item in payload["items"])
            purchase_request = PurchaseRequest(
                external_id=payload["external_id"],
                request_type=payload["request_type"],
                requester_id=requester.id,
                department=payload["department"],
                cost_center=payload["cost_center"],
                supplier_name=payload["supplier_name"],
                currency=payload["currency"],
                total_amount=total_amount,
                priority=payload["priority"],
                justification=payload["justification"],
                status=PurchaseRequestStatus.DRAFT,
                attachments=payload.get("attachments", []),
            )
            purchase_request.items = [
                PurchaseItem(
                    description=item["description"],
                    quantity=Decimal(str(item["quantity"])),
                    unit_price=Decimal(str(item["unit_price"])),
                    total_price=Decimal(str(item["total_price"])),
                    material_code=item["material_code"],
                )
                for item in payload["items"]
            ]
            self.session.add(purchase_request)
            await self.session.flush()
            await create_audit_log(
                self.session,
                actor,
                "purchase_request",
                purchase_request.id,
                "sap_imported",
                None,
                self.serialize_request(purchase_request),
                metadata={"external_id": purchase_request.external_id},
            )
            created_requests.append(purchase_request)
            await self.submit_request(purchase_request.id, actor=requester)
        return created_requests

    async def to_read_model(self, purchase_request: PurchaseRequest) -> PurchaseRequestRead:
        audit_logs = await self.get_audit_logs(purchase_request.id)
        response = PurchaseRequestRead.model_validate(purchase_request)
        response.audit_logs = [AuditLogRead.model_validate(item) for item in audit_logs]
        return response

    def _build_item(self, item: Any) -> PurchaseItem:
        payload = item if isinstance(item, dict) else item.model_dump()
        quantity = Decimal(str(payload["quantity"]))
        unit_price = Decimal(str(payload["unit_price"]))
        return PurchaseItem(
            description=payload["description"],
            quantity=quantity,
            unit_price=unit_price,
            total_price=quantity * unit_price,
            material_code=payload["material_code"],
        )

    def _calculate_total(self, items: list[Any]) -> Decimal:
        total = Decimal("0")
        for item in items:
            payload = item if isinstance(item, dict) else item.model_dump()
            total += Decimal(str(payload["quantity"])) * Decimal(str(payload["unit_price"]))
        return total

    def serialize_request(self, purchase_request: PurchaseRequest) -> dict[str, Any]:
        return {
            "id": purchase_request.id,
            "external_id": purchase_request.external_id,
            "request_type": purchase_request.request_type,
            "department": purchase_request.department,
            "cost_center": purchase_request.cost_center,
            "supplier_name": purchase_request.supplier_name,
            "currency": purchase_request.currency,
            "total_amount": float(purchase_request.total_amount),
            "priority": purchase_request.priority,
            "status": purchase_request.status,
            "current_approval_level": purchase_request.current_approval_level,
        }
