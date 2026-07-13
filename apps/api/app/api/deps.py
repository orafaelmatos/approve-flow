from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AppError
from app.core.security import decode_token
from app.messaging.bus import AzureServiceBusAdapter, LocalMessageBus
from app.models.user import User
from app.observability.metrics import MetricsRegistry

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_message_bus(request: Request) -> LocalMessageBus | AzureServiceBusAdapter:
    return request.app.state.message_bus


def get_sap_connector(request: Request):
    return request.app.state.sap_connector


def get_insights(request: Request):
    return request.app.state.insights


def get_metrics(request: Request) -> MetricsRegistry:
    return request.app.state.metrics


async def get_current_user(token: str = Depends(oauth2_scheme), session: AsyncSession = Depends(get_db)) -> User:
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise AppError(401, "Invalid access token.")
    result = await session.execute(select(User).where(User.id == payload["sub"]))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise AppError(401, "User not found.")
    return user


def require_roles(*roles: str) -> Callable:
    async def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise AppError(403, "You do not have permission to access this resource.")
        return current_user

    return dependency

