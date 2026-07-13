from __future__ import annotations

from sqlalchemy import select

from app.core.database import session_factory
from app.core.security import get_password_hash
from app.models.enums import UserRole
from app.models.purchase_request import PurchaseRequest
from app.models.user import User
from app.services.approval_rules import ApprovalRuleService


async def create_user(email: str, role: str, department: str) -> None:
    assert session_factory is not None
    async with session_factory() as session:
        session.add(
            User(
                name=email.split("@")[0].title(),
                email=email,
                role=role,
                department=department,
                hashed_password=get_password_hash("Demo123!"),
                is_active=True,
            )
        )
        await session.commit()


async def login(client, email: str) -> str:
    response = await client.post("/api/auth/login", json={"email": email, "password": "Demo123!"})
    assert response.status_code == 200
    return response.json()["access_token"]


async def test_auth_login_and_me(client):
    await create_user("admin@procureflow.local", UserRole.ADMIN, "Executive")
    token = await login(client, "admin@procureflow.local")
    response = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "admin@procureflow.local"


async def test_create_and_submit_purchase_request(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("requester@procureflow.local", UserRole.REQUESTER, "Operations")
    token = await login(client, "requester@procureflow.local")
    payload = {
        "request_type": "PR",
        "department": "Operations",
        "cost_center": "CC-1001",
        "supplier_name": "Atlas Packaging",
        "currency": "USD",
        "priority": "high",
        "justification": "Need packaging supplies",
        "items": [{"description": "Boxes", "quantity": 10, "unit_price": 100, "material_code": "MAT-100"}],
        "attachments": [],
    }
    create_response = await client.post("/api/purchase-requests", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert create_response.status_code == 201
    request_id = create_response.json()["id"]

    submit_response = await client.post(f"/api/purchase-requests/{request_id}/submit", headers={"Authorization": f"Bearer {token}"})
    assert submit_response.status_code == 200
    assert submit_response.json()["status"] == "pending_manager"


async def test_approval_rules_for_finance_threshold(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("finance@procureflow.local", UserRole.FINANCE, "Finance")
    assert session_factory is not None
    async with session_factory() as session:
        rules = ApprovalRuleService(session)
        await rules.ensure_defaults()
        workflow, _ = await rules.determine_workflow(total_amount=6000, department="Operations")
        assert [item.role for item in workflow] == ["approver", "finance"]


async def test_approval_rules_fallback_to_first_available_approver(client):
    await create_user("bruno.ops@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("carla.it@procureflow.local", UserRole.APPROVER, "IT")
    assert session_factory is not None
    async with session_factory() as session:
        rules = ApprovalRuleService(session)
        await rules.ensure_defaults()
        workflow, _ = await rules.determine_workflow(total_amount=1000, department="Facilities")
        assert workflow[0].role == UserRole.APPROVER
        assert workflow[0].user.email == "bruno.ops@procureflow.local"


async def test_approve_purchase_request(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("requester@procureflow.local", UserRole.REQUESTER, "Operations")
    requester_token = await login(client, "requester@procureflow.local")
    payload = {
        "request_type": "PR",
        "department": "Operations",
        "cost_center": "CC-1111",
        "supplier_name": "Nova Industrial Parts",
        "currency": "USD",
        "priority": "medium",
        "justification": "Spare parts",
        "items": [{"description": "Bearing", "quantity": 2, "unit_price": 900, "material_code": "MAT-200"}],
        "attachments": [],
    }
    create_response = await client.post("/api/purchase-requests", json=payload, headers={"Authorization": f"Bearer {requester_token}"})
    request_id = create_response.json()["id"]
    await client.post(f"/api/purchase-requests/{request_id}/submit", headers={"Authorization": f"Bearer {requester_token}"})

    manager_token = await login(client, "manager@procureflow.local")
    approve_response = await client.post(
        f"/api/approvals/{request_id}/approve",
        json={"comment": "Approved"},
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    assert approve_response.status_code == 200
    assert approve_response.json()["status"] in {"completed", "integration_pending", "approved"}


async def test_reject_purchase_request(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("requester@procureflow.local", UserRole.REQUESTER, "Operations")
    requester_token = await login(client, "requester@procureflow.local")
    payload = {
        "request_type": "PR",
        "department": "Operations",
        "cost_center": "CC-2222",
        "supplier_name": "Blue River Logistics",
        "currency": "USD",
        "priority": "medium",
        "justification": "Fuel cards",
        "items": [{"description": "Fuel", "quantity": 2, "unit_price": 400, "material_code": "MAT-300"}],
        "attachments": [],
    }
    create_response = await client.post("/api/purchase-requests", json=payload, headers={"Authorization": f"Bearer {requester_token}"})
    request_id = create_response.json()["id"]
    await client.post(f"/api/purchase-requests/{request_id}/submit", headers={"Authorization": f"Bearer {requester_token}"})

    manager_token = await login(client, "manager@procureflow.local")
    reject_response = await client.post(
        f"/api/approvals/{request_id}/reject",
        json={"comment": "Rejected due to missing budget."},
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    assert reject_response.status_code == 200
    assert reject_response.json()["status"] == "rejected"


async def test_audit_logs_created(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("requester@procureflow.local", UserRole.REQUESTER, "Operations")
    requester_token = await login(client, "requester@procureflow.local")
    payload = {
        "request_type": "PR",
        "department": "Operations",
        "cost_center": "CC-3333",
        "supplier_name": "Vertex Consulting",
        "currency": "USD",
        "priority": "low",
        "justification": "Advisory work",
        "items": [{"description": "Workshop", "quantity": 1, "unit_price": 800, "material_code": "MAT-400"}],
        "attachments": [],
    }
    response = await client.post("/api/purchase-requests", json=payload, headers={"Authorization": f"Bearer {requester_token}"})
    request_id = response.json()["id"]
    detail_response = await client.get(f"/api/purchase-requests/{request_id}", headers={"Authorization": f"Bearer {requester_token}"})
    assert detail_response.status_code == 200
    assert len(detail_response.json()["audit_logs"]) >= 1


async def test_scope_filters_requester_visibility(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("requester1@procureflow.local", UserRole.REQUESTER, "Operations")
    await create_user("requester2@procureflow.local", UserRole.REQUESTER, "Operations")
    token1 = await login(client, "requester1@procureflow.local")
    token2 = await login(client, "requester2@procureflow.local")
    payload = {
        "request_type": "PR",
        "department": "Operations",
        "cost_center": "CC-4444",
        "supplier_name": "Supplier",
        "currency": "USD",
        "priority": "medium",
        "justification": "Need items",
        "items": [{"description": "Item", "quantity": 1, "unit_price": 100, "material_code": "MAT-500"}],
        "attachments": [],
    }
    await client.post("/api/purchase-requests", json=payload, headers={"Authorization": f"Bearer {token1}"})
    list_response = await client.get("/api/purchase-requests", headers={"Authorization": f"Bearer {token2}"})
    assert list_response.status_code == 200
    assert list_response.json()["meta"]["total"] == 0


async def test_sap_import_and_status(client):
    await create_user("admin@procureflow.local", UserRole.ADMIN, "Executive")
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("finance@procureflow.local", UserRole.FINANCE, "Finance")
    await create_user("requester@procureflow.local", UserRole.REQUESTER, "Operations")
    token = await login(client, "admin@procureflow.local")
    import_response = await client.post("/api/integrations/sap/import", headers={"Authorization": f"Bearer {token}"})
    assert import_response.status_code == 200
    status_response = await client.get("/api/integrations/sap/status", headers={"Authorization": f"Bearer {token}"})
    assert status_response.status_code == 200
    assert status_response.json()["total"] >= 0


async def test_pagination_and_filters(client):
    await create_user("manager@procureflow.local", UserRole.APPROVER, "Operations")
    await create_user("requester@procureflow.local", UserRole.REQUESTER, "Operations")
    token = await login(client, "requester@procureflow.local")
    for index in range(3):
        payload = {
            "request_type": "PR",
            "department": "Operations",
            "cost_center": f"CC-55{index}",
            "supplier_name": f"Supplier {index}",
            "currency": "USD",
            "priority": "medium",
            "justification": f"Request {index}",
            "items": [{"description": "Item", "quantity": 1, "unit_price": 100 + index, "material_code": f"MAT-{index}"}],
            "attachments": [],
        }
        await client.post("/api/purchase-requests", json=payload, headers={"Authorization": f"Bearer {token}"})
    list_response = await client.get("/api/purchase-requests?page=1&page_size=2&search=Request", headers={"Authorization": f"Bearer {token}"})
    assert list_response.status_code == 200
    assert len(list_response.json()["items"]) == 2


async def test_integration_retry_flow(client):
    await create_user("admin@procureflow.local", UserRole.ADMIN, "Executive")
    token = await login(client, "admin@procureflow.local")
    assert session_factory is not None
    async with session_factory() as session:
        session.add(
            PurchaseRequest(
                request_type="PR",
                requester_id=(await session.execute(select(User.id).where(User.email == "admin@procureflow.local"))).scalar_one(),
                department="Executive",
                cost_center="CC-9999",
                supplier_name="Retry Supplier",
                currency="USD",
                total_amount=100,
                priority="medium",
                justification="Retry case",
                status="integration_failed",
                current_approval_level=1,
            )
        )
        await session.commit()
    status_response = await client.get("/api/integrations/sap/status", headers={"Authorization": f"Bearer {token}"})
    assert status_response.status_code == 200
