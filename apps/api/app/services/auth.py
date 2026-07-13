from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AppError
from app.core.security import create_access_token, create_refresh_token, decode_token, verify_password
from app.models.user import User
from app.schemas.auth import TokenPair


class LocalAuthProvider:
    async def authenticate(self, session: AsyncSession, email: str, password: str) -> User:
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user is None or not verify_password(password, user.hashed_password):
            raise AppError(401, "Invalid credentials.")
        if not user.is_active:
            raise AppError(403, "User is inactive.")
        return user


class EntraIDAuthProvider:
    async def authenticate(self, session: AsyncSession, email: str, password: str) -> User:
        raise AppError(501, "Microsoft Entra ID authentication is prepared but not configured in local mode.")


class AuthService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.provider = LocalAuthProvider() if settings.auth_provider == "local" else EntraIDAuthProvider()

    async def login(self, session: AsyncSession, email: str, password: str) -> TokenPair:
        user = await self.provider.authenticate(session, email, password)
        access_token = create_access_token(subject=user.id, extra_claims={"role": user.role, "email": user.email})
        refresh_token = create_refresh_token(subject=user.id)
        return TokenPair(access_token=access_token, refresh_token=refresh_token)

    async def refresh(self, session: AsyncSession, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise AppError(401, "Invalid refresh token.")
        result = await session.execute(select(User).where(User.id == payload["sub"]))
        user = result.scalar_one_or_none()
        if user is None or not user.is_active:
            raise AppError(401, "User not found.")
        access_token = create_access_token(subject=user.id, extra_claims={"role": user.role, "email": user.email})
        new_refresh_token = create_refresh_token(subject=user.id)
        return TokenPair(access_token=access_token, refresh_token=new_refresh_token)

