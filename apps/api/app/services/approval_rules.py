from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.models.approval_rule import ApprovalRule
from app.models.enums import PurchaseRequestStatus, RequestPriority, UserRole
from app.models.user import User

DEFAULT_RULES = [
    {
        "code": "manager_threshold",
        "name": "Manager approval threshold",
        "description": "Requests up to 5,000 require only a manager approval.",
        "config": {"max_amount": 5000, "levels": ["approver"]},
    },
    {
        "code": "finance_threshold",
        "name": "Finance approval threshold",
        "description": "Requests above 5,000 require manager and finance approvals.",
        "config": {"min_amount": 5000.01, "max_amount": 50000, "levels": ["approver", "finance"]},
    },
    {
        "code": "executive_threshold",
        "name": "Executive approval threshold",
        "description": "Requests above 50,000 require manager, finance, and admin approvals.",
        "config": {"min_amount": 50000.01, "levels": ["approver", "finance", "admin"]},
    },
    {
        "code": "cost_center_validation",
        "name": "Cost center validation",
        "description": "Purchase requests must contain a valid cost center prefix before approval.",
        "config": {"required_prefix": "CC-"},
    },
    {
        "code": "critical_priority",
        "name": "Critical priority highlighting",
        "description": "Critical requests are highlighted in the approval queue.",
        "config": {"highlight": True, "priority": "critical"},
    },
]


@dataclass
class WorkflowAssignee:
    level: int
    role: UserRole
    user: User


class ApprovalRuleService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_defaults(self) -> None:
        existing = {
            rule.code: rule
            for rule in (
                await self.session.execute(select(ApprovalRule))
            ).scalars().all()
        }
        for payload in DEFAULT_RULES:
            if payload["code"] not in existing:
                self.session.add(ApprovalRule(**payload, is_active=True))
        await self.session.flush()

    async def list_rules(self) -> list[ApprovalRule]:
        await self.ensure_defaults()
        result = await self.session.execute(select(ApprovalRule).order_by(ApprovalRule.name))
        return result.scalars().all()

    async def update_rules(self, updates: list[dict]) -> list[ApprovalRule]:
        rules_by_id = {
            rule.id: rule
            for rule in (
                await self.session.execute(select(ApprovalRule))
            ).scalars().all()
        }
        for update in updates:
            rule = rules_by_id.get(update["id"])
            if not rule:
                raise AppError(404, f"Approval rule {update['id']} not found.")
            if "config" in update and update["config"] is not None:
                rule.config = update["config"]
            if "description" in update and update["description"] is not None:
                rule.description = update["description"]
            if "is_active" in update and update["is_active"] is not None:
                rule.is_active = update["is_active"]
        await self.session.flush()
        return await self.list_rules()

    async def validate_cost_center(self, cost_center: str) -> None:
        rules = {rule.code: rule for rule in await self.list_rules()}
        prefix = rules["cost_center_validation"].config.get("required_prefix", "CC-")
        if not cost_center.startswith(prefix):
            raise AppError(400, "Cost center is invalid and cannot be approved.")

    async def determine_workflow(self, total_amount: Decimal, department: str) -> tuple[list[WorkflowAssignee], PurchaseRequestStatus]:
        rules = {rule.code: rule for rule in await self.list_rules() if rule.is_active}
        if total_amount <= Decimal(str(rules["manager_threshold"].config["max_amount"])):
            levels = rules["manager_threshold"].config["levels"]
        elif total_amount <= Decimal(str(rules["finance_threshold"].config["max_amount"])):
            levels = rules["finance_threshold"].config["levels"]
        else:
            levels = rules["executive_threshold"].config["levels"]

        users = {
            role: await self._pick_user_for_role(UserRole(role), department)
            for role in levels
        }
        status = PurchaseRequestStatus.PENDING_MANAGER if levels[0] == UserRole.APPROVER else PurchaseRequestStatus.PENDING_FINANCE
        workflow = [WorkflowAssignee(level=index + 1, role=UserRole(role), user=users[role]) for index, role in enumerate(levels)]
        return workflow, status

    async def is_critical(self, priority: str) -> bool:
        rules = {rule.code: rule for rule in await self.list_rules()}
        priority_rule = rules["critical_priority"]
        return priority_rule.is_active and priority == priority_rule.config.get("priority", RequestPriority.CRITICAL)

    async def _pick_user_for_role(self, role: UserRole, department: str) -> User:
        query = select(User).where(User.role == role, User.is_active.is_(True))
        if role == UserRole.APPROVER:
            query = query.where(User.department == department)
        result = await self.session.execute(query.order_by(User.name))
        user = result.scalars().first()
        if user is None and role == UserRole.APPROVER:
            fallback = await self.session.execute(
                select(User).where(User.role == UserRole.APPROVER, User.is_active.is_(True)).order_by(User.name)
            )
            user = fallback.scalars().first()
        if user is None:
            raise AppError(400, f"No active user configured for role {role}.")
        return user
