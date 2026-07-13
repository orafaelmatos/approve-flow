from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_insights, get_message_bus, get_metrics, get_sap_connector
from app.models.user import User
from app.schemas.common import PaginatedResponse, PaginationMeta
from app.schemas.purchase_request import DecisionPayload, PurchaseRequestCreate, PurchaseRequestFilterParams, PurchaseRequestRead, PurchaseRequestUpdate
from app.services.approvals import ApprovalService
from app.services.purchase_requests import PurchaseRequestService

router = APIRouter()


@router.get("", response_model=PaginatedResponse[PurchaseRequestRead])
async def list_purchase_requests(
    params: PurchaseRequestFilterParams = Depends(),
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    result = await service.list_requests(current_user, params)
    items = [await service.to_read_model(purchase_request) for purchase_request in result["items"]]
    return PaginatedResponse(items=items, meta=PaginationMeta(page=params.page, page_size=params.page_size, total=result["total"]))


@router.post("", response_model=PurchaseRequestRead, status_code=status.HTTP_201_CREATED)
async def create_purchase_request(
    payload: PurchaseRequestCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.create_request(current_user, payload)
    await session.commit()
    return await service.to_read_model(purchase_request)


@router.get("/{request_id}", response_model=PurchaseRequestRead)
async def get_purchase_request(
    request_id: str,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.get_request(request_id, current_user)
    return await service.to_read_model(purchase_request)


@router.patch("/{request_id}", response_model=PurchaseRequestRead)
async def update_purchase_request(
    request_id: str,
    payload: PurchaseRequestUpdate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.update_request(request_id, current_user, payload)
    await session.commit()
    return await service.to_read_model(purchase_request)


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_purchase_request(
    request_id: str,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    await service.delete_request(request_id, current_user)
    await session.commit()
    return None


@router.post("/{request_id}/submit", response_model=PurchaseRequestRead)
async def submit_purchase_request(
    request_id: str,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.submit_request(request_id, current_user)
    await session.commit()
    return await service.to_read_model(purchase_request)


@router.post("/{request_id}/cancel", response_model=PurchaseRequestRead)
async def cancel_purchase_request(
    request_id: str,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    purchase_request = await service.cancel_request(request_id, current_user)
    await session.commit()
    return await service.to_read_model(purchase_request)


@router.post("/{request_id}/approve", response_model=PurchaseRequestRead)
async def approve_purchase_request(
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
    purchase_request = await service.approve(request_id, current_user, payload.comment)
    await session.commit()
    request_service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    return await request_service.to_read_model(purchase_request)


@router.post("/{request_id}/reject", response_model=PurchaseRequestRead)
async def reject_purchase_request(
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
    purchase_request = await service.reject(request_id, current_user, payload.comment)
    await session.commit()
    request_service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    return await request_service.to_read_model(purchase_request)
