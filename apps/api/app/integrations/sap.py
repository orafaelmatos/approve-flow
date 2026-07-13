from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
import random
from uuid import uuid4

import httpx

from app.core.exceptions import AppError


@dataclass
class SAPRequestPayload:
    external_id: str
    request_type: str
    department: str
    cost_center: str
    supplier_name: str
    currency: str
    priority: str
    justification: str
    attachments: list[dict]
    items: list[dict]


class SAPConnector:
    async def import_purchase_requests(self) -> list[dict]:
        raise NotImplementedError

    async def send_approval_result(self, request_id: str, status: str) -> None:
        raise NotImplementedError


class MockSAPConnector(SAPConnector):
    def __init__(self) -> None:
        self.random = random.Random(42)
        self.suppliers: Sequence[str] = (
            "Global Tech Supplies",
            "Nova Industrial Parts",
            "Blue River Logistics",
            "Vertex Consulting",
            "Atlas Packaging",
        )
        self.departments: Sequence[str] = ("Operations", "Finance", "IT", "Procurement", "Facilities")
        self.currencies: Sequence[str] = ("USD", "BRL", "EUR")
        self.priorities: Sequence[str] = ("medium", "high", "critical", "low")

    async def import_purchase_requests(self) -> list[dict]:
        payloads: list[dict] = []
        for index in range(4):
            quantity = self.random.randint(1, 8)
            unit_price = Decimal(str(self.random.randint(150, 1600)))
            total_price = unit_price * quantity
            payloads.append(
                SAPRequestPayload(
                    external_id=f"SAP-PR-{uuid4().hex[:8].upper()}",
                    request_type=self.random.choice(["PR", "PO"]),
                    department=self.random.choice(self.departments),
                    cost_center=f"CC-{self.random.randint(1000, 9999)}",
                    supplier_name=self.random.choice(self.suppliers),
                    currency=self.random.choice(self.currencies),
                    priority=self.random.choice(self.priorities),
                    justification=f"Auto-imported purchase request batch #{index + 1}",
                    attachments=[
                        {"name": "spec-sheet.pdf", "type": "pdf"},
                        {"name": "quote-email.eml", "type": "email"},
                    ],
                    items=[
                        {
                            "description": f"Material lot {index + 1}",
                            "quantity": quantity,
                            "unit_price": float(unit_price),
                            "total_price": float(total_price),
                            "material_code": f"MAT-{self.random.randint(10000, 99999)}",
                        }
                    ],
                ).__dict__
            )
        return payloads

    async def send_approval_result(self, request_id: str, status: str) -> None:
        if request_id.endswith("FAIL"):
            raise AppError(502, "Mock SAP connector failed to process the approval result.")


class RESTSAPConnector(SAPConnector):
    def __init__(self, base_url: str | None) -> None:
        self.base_url = base_url

    async def import_purchase_requests(self) -> list[dict]:
        if not self.base_url:
            raise AppError(503, "SAP REST connector is not configured.")
        async with httpx.AsyncClient(base_url=self.base_url, timeout=10.0) as client:
            response = await client.get("/purchase-requests")
            response.raise_for_status()
            return response.json()

    async def send_approval_result(self, request_id: str, status: str) -> None:
        if not self.base_url:
            raise AppError(503, "SAP REST connector is not configured.")
        async with httpx.AsyncClient(base_url=self.base_url, timeout=10.0) as client:
            response = await client.post("/approval-results", json={"request_id": request_id, "status": status})
            response.raise_for_status()

