from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import MoneyModel, SearchParams, UserSummary


class PurchaseItemCreate(BaseModel):
    description: str
    quantity: float = Field(gt=0)
    unit_price: float = Field(gt=0)
    material_code: str


class PurchaseItemRead(MoneyModel):
    id: str
    description: str
    quantity: float
    unit_price: float
    total_price: float
    material_code: str


class PurchaseRequestCreate(BaseModel):
    external_id: str | None = None
    request_type: str
    department: str
    cost_center: str
    supplier_name: str
    currency: str = "USD"
    priority: str
    justification: str
    items: list[PurchaseItemCreate]
    attachments: list[dict] = Field(default_factory=list)


class PurchaseRequestUpdate(BaseModel):
    department: str | None = None
    cost_center: str | None = None
    supplier_name: str | None = None
    currency: str | None = None
    priority: str | None = None
    justification: str | None = None
    items: list[PurchaseItemCreate] | None = None
    attachments: list[dict] | None = None


class DecisionPayload(BaseModel):
    comment: str = Field(min_length=3, max_length=500)


class PurchaseRequestFilterParams(SearchParams):
    status: str | None = None
    department: str | None = None
    priority: str | None = None
    min_amount: float | None = None
    max_amount: float | None = None

    @field_validator("max_amount")
    @classmethod
    def validate_range(cls, max_amount: float | None, info) -> float | None:
        min_amount = info.data.get("min_amount")
        if max_amount is not None and min_amount is not None and max_amount < min_amount:
            raise ValueError("max_amount must be greater than or equal to min_amount.")
        return max_amount


class ApprovalStepRead(MoneyModel):
    id: str
    approver_id: str
    approval_level: int
    status: str
    comment: str | None
    decided_at: datetime | None
    approver: UserSummary


class AuditLogRead(MoneyModel):
    id: str
    user_id: str
    entity_type: str
    entity_id: str
    action: str
    previous_state: dict | None
    new_state: dict | None
    metadata: dict | None = Field(alias="metadata_json")
    created_at: datetime


class PurchaseRequestRead(MoneyModel):
    id: str
    external_id: str | None
    request_type: str
    requester_id: str
    department: str
    cost_center: str
    supplier_name: str
    currency: str
    total_amount: float
    priority: str
    justification: str
    status: str
    current_approval_level: int
    created_at: datetime
    updated_at: datetime
    attachments: list[dict] | None
    requester: UserSummary
    items: list[PurchaseItemRead]
    approval_steps: list[ApprovalStepRead] = Field(default_factory=list)
    audit_logs: list[AuditLogRead] = Field(default_factory=list)

