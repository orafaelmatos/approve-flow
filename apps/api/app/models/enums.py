from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    REQUESTER = "requester"
    APPROVER = "approver"
    FINANCE = "finance"
    ADMIN = "admin"


class RequestType(StrEnum):
    PR = "PR"
    PO = "PO"


class RequestPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PurchaseRequestStatus(StrEnum):
    DRAFT = "draft"
    PENDING_MANAGER = "pending_manager"
    PENDING_FINANCE = "pending_finance"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    INTEGRATION_PENDING = "integration_pending"
    INTEGRATION_FAILED = "integration_failed"
    COMPLETED = "completed"


class ApprovalStepStatus(StrEnum):
    WAITING = "waiting"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SKIPPED = "skipped"


class IntegrationStatus(StrEnum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"

