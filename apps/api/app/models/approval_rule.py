from __future__ import annotations

from sqlalchemy import Boolean, Index, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampedUUIDMixin


class ApprovalRule(TimestampedUUIDMixin, Base):
    __tablename__ = "approval_rules"
    __table_args__ = (Index("ix_approval_rules_code", "code", unique=True),)

    code: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    config: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

