from __future__ import annotations

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.integrations.azure import ApplicationInsightsAdapter
from app.integrations.sap import MockSAPConnector
from app.messaging.bus import LocalMessageBus
from app.models.enums import PurchaseRequestStatus, RequestPriority, RequestType, UserRole
from app.models.integration_event import IntegrationEvent
from app.models.purchase_request import PurchaseRequest
from app.models.user import User
from app.observability.metrics import MetricsRegistry
from app.schemas.purchase_request import DecisionPayload, PurchaseItemCreate, PurchaseRequestCreate
from app.services.approvals import ApprovalService
from app.services.approval_rules import ApprovalRuleService
from app.services.integrations import IntegrationService
from app.services.purchase_requests import PurchaseRequestService
from app.services.realtime import RealtimeHub

DEMO_PASSWORD = "Demo123!"


async def seed_demo_data(session: AsyncSession) -> None:
    existing = await session.scalar(select(User.id).limit(1))
    if existing:
        return

    users = [
        User(name="Paula Admin", email="admin@procureflow.local", role=UserRole.ADMIN, department="Executive", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
        User(name="Bruno Manager", email="manager.ops@procureflow.local", role=UserRole.APPROVER, department="Operations", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
        User(name="Carla Manager", email="manager.it@procureflow.local", role=UserRole.APPROVER, department="IT", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
        User(name="Fabio Finance", email="finance@procureflow.local", role=UserRole.FINANCE, department="Finance", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
        User(name="Ana Requester", email="ana@procureflow.local", role=UserRole.REQUESTER, department="Operations", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
        User(name="Diego Requester", email="diego@procureflow.local", role=UserRole.REQUESTER, department="IT", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
        User(name="Luiza Requester", email="luiza@procureflow.local", role=UserRole.REQUESTER, department="Facilities", hashed_password=get_password_hash(DEMO_PASSWORD), is_active=True),
    ]
    session.add_all(users)
    await session.flush()

    hub = RealtimeHub()
    bus = LocalMessageBus(hub)
    metrics = MetricsRegistry()
    insights = ApplicationInsightsAdapter(None)
    sap = MockSAPConnector()

    rule_service = ApprovalRuleService(session)
    await rule_service.ensure_defaults()

    request_service = PurchaseRequestService(session, bus, sap, insights, metrics)
    approval_service = ApprovalService(session, bus, sap, insights, metrics)
    integration_service = IntegrationService(session, bus, sap, insights, metrics)

    requesters = [user for user in users if user.role == UserRole.REQUESTER]
    definitions = [
        ("Office laptops refresh", requesters[1], "IT", 4, 1400, RequestPriority.HIGH),
        ("Forklift maintenance", requesters[0], "Operations", 2, 1900, RequestPriority.MEDIUM),
        ("Plant safety PPE", requesters[0], "Operations", 10, 280, RequestPriority.CRITICAL),
        ("Warehouse lighting retrofit", requesters[2], "Facilities", 16, 530, RequestPriority.HIGH),
        ("Cloud monitoring renewal", requesters[1], "IT", 1, 6200, RequestPriority.HIGH),
        ("Branch office furniture", requesters[2], "Facilities", 12, 750, RequestPriority.LOW),
        ("ERP consulting sprint", requesters[1], "IT", 20, 3400, RequestPriority.CRITICAL),
        ("Fleet fuel cards", requesters[0], "Operations", 18, 320, RequestPriority.MEDIUM),
        ("Forklift replacement", requesters[0], "Operations", 1, 68000, RequestPriority.CRITICAL),
        ("Datacenter switch upgrade", requesters[1], "IT", 4, 9100, RequestPriority.HIGH),
        ("Packaging supplier contract", requesters[0], "Operations", 30, 260, RequestPriority.MEDIUM),
        ("Fire suppression inspection", requesters[2], "Facilities", 5, 960, RequestPriority.HIGH),
        ("Travel expense cards", requesters[2], "Facilities", 8, 410, RequestPriority.LOW),
        ("Cybersecurity tabletop drill", requesters[1], "IT", 3, 2200, RequestPriority.MEDIUM),
        ("Emergency generator overhaul", requesters[2], "Facilities", 2, 26000, RequestPriority.CRITICAL),
    ]

    created_requests: list[PurchaseRequest] = []
    for index, definition in enumerate(definitions, start=1):
        title, requester, department, quantity, unit_price, priority = definition
        payload = PurchaseRequestCreate(
            request_type=RequestType.PR if index % 2 else RequestType.PO,
            department=department,
            cost_center=f"CC-{1000 + index}",
            supplier_name=f"Supplier {index}",
            currency="USD",
            priority=priority,
            justification=title,
            items=[
                PurchaseItemCreate(
                    description=title,
                    quantity=quantity,
                    unit_price=unit_price,
                    material_code=f"MAT-{10000 + index}",
                )
            ],
            attachments=[{"name": "quote.pdf", "type": "pdf"}],
        )
        purchase_request = await request_service.create_request(requester, payload)
        await request_service.submit_request(purchase_request.id, requester)
        created_requests.append(await request_service.get_request(purchase_request.id, requester))

    manager_ops = users[1]
    manager_it = users[2]
    finance = users[3]
    admin = users[0]

    for purchase_request in created_requests[:4]:
        actor = manager_it if purchase_request.department == "IT" else manager_ops
        await approval_service.approve(purchase_request.id, actor, "Looks good from management.")

    for purchase_request in created_requests[4:7]:
        actor = manager_it if purchase_request.department == "IT" else manager_ops
        await approval_service.approve(purchase_request.id, actor, "Manager approved.")
        await approval_service.approve(purchase_request.id, finance, "Finance approved.")

    await approval_service.reject(created_requests[7].id, manager_ops, "Budget exhausted for this cycle.")

    await approval_service.approve(created_requests[8].id, manager_ops, "Operationally justified.")
    await approval_service.approve(created_requests[8].id, finance, "Finance approved.")
    await approval_service.approve(created_requests[8].id, admin, "Executive approval granted.")

    await approval_service.approve(created_requests[9].id, manager_it, "Approved with vendor comparison.")
    await approval_service.approve(created_requests[9].id, finance, "Finance approved.")

    created_requests[10].status = PurchaseRequestStatus.CANCELLED
    created_requests[10].current_approval_level = 0

    created_requests[11].status = PurchaseRequestStatus.DRAFT
    created_requests[11].approval_steps.clear()

    created_requests[12].status = PurchaseRequestStatus.PENDING_MANAGER

    await approval_service.approve(created_requests[13].id, manager_it, "Training approved.")

    failed_request = created_requests[14]
    await approval_service.approve(failed_request.id, users[1] if failed_request.department != "IT" else manager_it, "Operational urgency confirmed.")
    await approval_service.approve(failed_request.id, finance, "Finance approved.")
    failed_request.status = PurchaseRequestStatus.INTEGRATION_FAILED
    session.add(
        IntegrationEvent(
            source="procureflow",
            event_type="approval_result",
            payload={"request_id": failed_request.id, "status": "approved"},
            status="failed",
            retry_count=1,
            error_message="Simulated SAP timeout.",
        )
    )
    session.add(
        IntegrationEvent(
            source="procureflow",
            event_type="approval_result",
            payload={"request_id": created_requests[4].id, "status": "approved"},
            status="failed",
            retry_count=2,
            error_message="Simulated SAP payload validation error.",
        )
    )

    await session.flush()
