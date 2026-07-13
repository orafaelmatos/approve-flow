from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampedUUIDMixin
from app.models.enums import ApprovalStepStatus


class ApprovalStep(TimestampedUUIDMixin, Base):
    __tablename__ = "approval_steps"
    __table_args__ = (
        Index("ix_approval_steps_purchase_request_id", "purchase_request_id"),
        Index("ix_approval_steps_approver_id", "approver_id"),
    )

    purchase_request_id: Mapped[str] = mapped_column(ForeignKey("purchase_requests.id", ondelete="CASCADE"), nullable=False)
    approver_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    approval_level: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[ApprovalStepStatus] = mapped_column(String(20), nullable=False, default=ApprovalStepStatus.WAITING)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    purchase_request = relationship("PurchaseRequest", back_populates="approval_steps")
    approver = relationship("User", back_populates="approvals")

