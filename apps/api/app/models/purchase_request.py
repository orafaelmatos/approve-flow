from __future__ import annotations

from decimal import Decimal

from sqlalchemy import ForeignKey, Index, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampedUUIDMixin
from app.models.enums import PurchaseRequestStatus, RequestPriority, RequestType


class PurchaseRequest(TimestampedUUIDMixin, Base):
    __tablename__ = "purchase_requests"
    __table_args__ = (
        Index("ix_purchase_requests_status", "status"),
        Index("ix_purchase_requests_requester_id", "requester_id"),
        Index("ix_purchase_requests_department", "department"),
        Index("ix_purchase_requests_cost_center", "cost_center"),
        Index("ix_purchase_requests_created_at", "created_at"),
        Index("ix_purchase_requests_current_approval_level", "current_approval_level"),
    )

    external_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    request_type: Mapped[RequestType] = mapped_column(String(20), nullable=False)
    requester_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    department: Mapped[str] = mapped_column(String(120), nullable=False)
    cost_center: Mapped[str] = mapped_column(String(120), nullable=False)
    supplier_name: Mapped[str] = mapped_column(String(200), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="USD")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    priority: Mapped[RequestPriority] = mapped_column(String(20), nullable=False)
    justification: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[PurchaseRequestStatus] = mapped_column(String(50), nullable=False, default=PurchaseRequestStatus.DRAFT)
    current_approval_level: Mapped[int] = mapped_column(default=0, nullable=False)
    attachments: Mapped[list[dict] | None] = mapped_column(JSON, default=list, nullable=True)

    requester = relationship("User", back_populates="requests")
    items = relationship("PurchaseItem", back_populates="purchase_request", cascade="all, delete-orphan")
    approval_steps = relationship(
        "ApprovalStep",
        back_populates="purchase_request",
        cascade="all, delete-orphan",
        order_by="ApprovalStep.approval_level",
    )


class PurchaseItem(TimestampedUUIDMixin, Base):
    __tablename__ = "purchase_items"

    purchase_request_id: Mapped[str] = mapped_column(ForeignKey("purchase_requests.id", ondelete="CASCADE"), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    material_code: Mapped[str] = mapped_column(String(120), nullable=False)

    purchase_request = relationship("PurchaseRequest", back_populates="items")

