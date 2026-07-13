from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_insights, get_message_bus, get_metrics, get_sap_connector
from app.models.user import User
from app.schemas.purchase_request import ApprovalStepRead, DecisionPayload, PurchaseRequestRead
from app.services.approvals import ApprovalService
from app.services.purchase_requests import PurchaseRequestService

router = APIRouter()


@router.get("/pending", response_model=list[PurchaseRequestRead])
async def pending_approvals(
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = ApprovalService(session, message_bus, sap_connector, insights, metrics)
    request_service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    pending = await service.list_pending(current_user)
    return [await request_service.to_read_model(purchase_request) for purchase_request in pending]


@router.get("/history", response_model=list[ApprovalStepRead])
async def approval_history(
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = ApprovalService(session, message_bus, sap_connector, insights, metrics)
    history = await service.list_history(current_user)
    return [ApprovalStepRead.model_validate(item) for item in history]


@router.post("/{request_id}/approve", response_model=PurchaseRequestRead)
async def approve_from_queue(
    request_id: str,
    payload: DecisionPayload,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = ApprovalService(session, message_bus, sap_connector, insights, metrics)
    request_service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.approve(request_id, current_user, payload.comment)
    await session.commit()
    return await request_service.to_read_model(purchase_request)


@router.post("/{request_id}/reject", response_model=PurchaseRequestRead)
async def reject_from_queue(
    request_id: str,
    payload: DecisionPayload,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = ApprovalService(session, message_bus, sap_connector, insights, metrics)
    request_service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.reject(request_id, current_user, payload.comment)
    await session.commit()
    return await request_service.to_read_model(purchase_request)
