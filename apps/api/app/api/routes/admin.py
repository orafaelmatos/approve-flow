from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_roles
from app.schemas.admin import AdminUserCreate, AdminUserRead, AdminUserUpdate, ApprovalRuleRead, ApprovalRuleUpdate
from app.services.admin import AdminService
from app.services.approval_rules import ApprovalRuleService

router = APIRouter()


@router.get("/users", response_model=list[AdminUserRead])
async def list_users(
    session: AsyncSession = Depends(get_db), _=Depends(require_roles("admin"))
):
    service = AdminService(session)
    return [AdminUserRead.model_validate(user) for user in await service.list_users()]


@router.post("/users", response_model=AdminUserRead)
async def create_user(
    payload: AdminUserCreate,
    session: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    service = AdminService(session)
    user = await service.create_user(payload.model_dump())
    await session.commit()
    return AdminUserRead.model_validate(user)


@router.patch("/users/{user_id}", response_model=AdminUserRead)
async def update_user(
    user_id: str,
    payload: AdminUserUpdate,
    session: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    service = AdminService(session)
    user = await service.update_user(user_id, payload.model_dump(exclude_unset=True))
    await session.commit()
    return AdminUserRead.model_validate(user)


@router.get("/approval-rules", response_model=list[ApprovalRuleRead])
async def list_approval_rules(
    session: AsyncSession = Depends(get_db), _=Depends(require_roles("admin"))
):
    service = ApprovalRuleService(session)
    rules = await service.list_rules()
    return [ApprovalRuleRead.model_validate(rule) for rule in rules]


@router.patch("/approval-rules", response_model=list[ApprovalRuleRead])
async def update_approval_rules(
    payload: list[ApprovalRuleUpdate],
    session: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    service = ApprovalRuleService(session)
    rules = await service.update_rules([item.model_dump(exclude_unset=True) for item in payload])
    await session.commit()
    return [ApprovalRuleRead.model_validate(rule) for rule in rules]

