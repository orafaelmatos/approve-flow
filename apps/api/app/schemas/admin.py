from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import EmailAddress, ORMModel


class AdminUserCreate(BaseModel):
    name: str
    email: EmailAddress
    role: str
    department: str
    password: str


class AdminUserUpdate(BaseModel):
    name: str | None = None
    role: str | None = None
    department: str | None = None
    is_active: bool | None = None
    password: str | None = None


class AdminUserRead(ORMModel):
    id: str
    name: str
    email: EmailAddress
    role: str
    department: str
    is_active: bool


class ApprovalRuleRead(ORMModel):
    id: str
    code: str
    name: str
    description: str
    config: dict
    is_active: bool


class ApprovalRuleUpdate(BaseModel):
    id: str
    config: dict | None = None
    is_active: bool | None = None
    description: str | None = None
