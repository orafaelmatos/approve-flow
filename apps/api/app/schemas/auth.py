from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import EmailAddress, ORMModel


class LoginRequest(BaseModel):
    email: EmailAddress
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class CurrentUserResponse(ORMModel):
    id: str
    name: str
    email: EmailAddress
    role: str
    department: str
    is_active: bool
