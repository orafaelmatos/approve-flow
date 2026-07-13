from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    pending_requests: int
    pending_amount: float
    approved_requests: int
    rejected_requests: int
    average_approval_hours: float
    integration_failures: int


class ApprovalMetricPoint(BaseModel):
    label: str
    approved: int
    rejected: int


class SpendByDepartmentPoint(BaseModel):
    department: str
    amount: float


class RecentActivityItem(BaseModel):
    id: str
    action: str
    entity_type: str
    entity_id: str
    actor_name: str
    created_at: datetime

