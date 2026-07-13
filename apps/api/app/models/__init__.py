from app.models.approval_rule import ApprovalRule
from app.models.approval_step import ApprovalStep
from app.models.audit_log import AuditLog
from app.models.integration_event import IntegrationEvent
from app.models.purchase_request import PurchaseItem, PurchaseRequest
from app.models.user import User

all_models = [
    ApprovalRule,
    ApprovalStep,
    AuditLog,
    IntegrationEvent,
    PurchaseItem,
    PurchaseRequest,
    User,
]

