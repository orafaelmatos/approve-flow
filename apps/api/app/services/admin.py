from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.security import get_password_hash
from app.models.user import User
from app.services.approval_rules import ApprovalRuleService


class AdminService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.rule_service = ApprovalRuleService(session)

    async def list_users(self) -> list[User]:
        result = await self.session.execute(select(User).order_by(User.name))
        return result.scalars().all()

    async def create_user(self, payload: dict) -> User:
        result = await self.session.execute(select(User).where(User.email == payload["email"]))
        if result.scalar_one_or_none():
            raise AppError(400, "A user with this email already exists.")
        user = User(
            name=payload["name"],
            email=payload["email"],
            role=payload["role"],
            department=payload["department"],
            hashed_password=get_password_hash(payload["password"]),
            is_active=True,
        )
        self.session.add(user)
        await self.session.flush()
        return user

    async def update_user(self, user_id: str, payload: dict) -> User:
        result = await self.session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user is None:
            raise AppError(404, "User not found.")
        for field, value in payload.items():
            if value is None:
                continue
            if field == "password":
                user.hashed_password = get_password_hash(value)
            else:
                setattr(user, field, value)
        await self.session.flush()
        return user

