from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_insights, get_message_bus, get_metrics, get_sap_connector, require_roles
from app.models.user import User
from app.schemas.integration import IntegrationEventRead, IntegrationStatusSummary, SAPImportResponse
from app.services.integrations import IntegrationService
from app.services.purchase_requests import PurchaseRequestService

router = APIRouter()


@router.post("/sap/import", response_model=SAPImportResponse)
async def import_from_sap(
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("finance", "admin")),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = PurchaseRequestService(session, message_bus, sap_connector, insights, metrics)
    requests = await service.import_from_sap(current_user)
    await session.commit()
    return SAPImportResponse(imported=len(requests), request_ids=[item.id for item in requests])


@router.post("/sap/{event_id}/retry", response_model=IntegrationEventRead)
async def retry_integration(
    event_id: str,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("admin")),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = IntegrationService(session, message_bus, sap_connector, insights, metrics)
    event = await service.retry_event(event_id)
    await session.commit()
    if event is None:
        raise HTTPException(status_code=404, detail="Integration event not found.")
    return IntegrationEventRead.model_validate(event)


@router.get("/sap/status", response_model=IntegrationStatusSummary)
async def integration_status(
    session: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
    message_bus=Depends(get_message_bus),
    sap_connector=Depends(get_sap_connector),
    insights=Depends(get_insights),
    metrics=Depends(get_metrics),
):
    service = IntegrationService(session, message_bus, sap_connector, insights, metrics)
    summary = await service.status_summary()
    return IntegrationStatusSummary(
        total=summary["total"],
        failed=summary["failed"],
        pending=summary["pending"],
        processed=summary["processed"],
        events=[IntegrationEventRead.model_validate(item) for item in summary["events"]],
    )
