from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.azure import ApplicationInsightsAdapter
from app.integrations.sap import SAPConnector
from app.messaging.bus import LocalMessageBus
from app.models.enums import IntegrationStatus, PurchaseRequestStatus
from app.models.integration_event import IntegrationEvent
from app.models.purchase_request import PurchaseRequest
from app.observability.metrics import MetricsRegistry


class IntegrationService:
    def __init__(
        self,
        session: AsyncSession,
        message_bus: LocalMessageBus,
        sap_connector: SAPConnector,
        insights: ApplicationInsightsAdapter,
        metrics: MetricsRegistry,
    ) -> None:
        self.session = session
        self.message_bus = message_bus
        self.sap_connector = sap_connector
        self.insights = insights
        self.metrics = metrics

    async def send_approval_result(self, purchase_request: PurchaseRequest, status: str) -> IntegrationEvent:
        event = IntegrationEvent(
            source="procureflow",
            event_type="approval_result",
            payload={"request_id": purchase_request.id, "status": status, "external_id": purchase_request.external_id},
            status=IntegrationStatus.PENDING,
        )
        self.session.add(event)
        await self.session.flush()
        try:
            await self.sap_connector.send_approval_result(purchase_request.id, status)
            event.status = IntegrationStatus.PROCESSED
            event.processed_at = datetime.now(UTC)
            event.error_message = None
            purchase_request.status = PurchaseRequestStatus.COMPLETED
            await self.message_bus.publish(
                "integration.completed",
                {"request_id": purchase_request.id, "event_id": event.id, "status": purchase_request.status},
            )
            await self.insights.track_event("integration.completed", {"request_id": purchase_request.id})
        except Exception as exc:
            event.status = IntegrationStatus.FAILED
            event.error_message = str(exc)
            event.retry_count += 1
            purchase_request.status = PurchaseRequestStatus.INTEGRATION_FAILED
            self.metrics.increment("integration_errors")
            await self.message_bus.publish(
                "integration.failed",
                {"request_id": purchase_request.id, "event_id": event.id, "error": str(exc)},
            )
            await self.insights.track_exception("integration.failed", str(exc), {"request_id": purchase_request.id})
        await self.session.flush()
        return event

    async def list_events(self) -> list[IntegrationEvent]:
        result = await self.session.execute(select(IntegrationEvent).order_by(IntegrationEvent.created_at.desc()))
        return result.scalars().all()

    async def status_summary(self) -> dict:
        failed = await self.session.scalar(select(func.count()).select_from(IntegrationEvent).where(IntegrationEvent.status == IntegrationStatus.FAILED))
        pending = await self.session.scalar(select(func.count()).select_from(IntegrationEvent).where(IntegrationEvent.status == IntegrationStatus.PENDING))
        processed = await self.session.scalar(select(func.count()).select_from(IntegrationEvent).where(IntegrationEvent.status == IntegrationStatus.PROCESSED))
        total = await self.session.scalar(select(func.count()).select_from(IntegrationEvent))
        events = await self.list_events()
        return {
            "total": total or 0,
            "failed": failed or 0,
            "pending": pending or 0,
            "processed": processed or 0,
            "events": events,
        }

    async def retry_event(self, event_id: str) -> IntegrationEvent | None:
        result = await self.session.execute(select(IntegrationEvent).where(IntegrationEvent.id == event_id))
        event = result.scalar_one_or_none()
        if event is None:
            return None
        if event.event_type == "approval_result":
            request_id = event.payload["request_id"]
            request_result = await self.session.execute(select(PurchaseRequest).where(PurchaseRequest.id == request_id))
            purchase_request = request_result.scalar_one()
            try:
                await self.sap_connector.send_approval_result(request_id, event.payload["status"])
                event.status = IntegrationStatus.PROCESSED
                event.processed_at = datetime.now(UTC)
                event.error_message = None
                purchase_request.status = PurchaseRequestStatus.COMPLETED
            except Exception as exc:
                event.status = IntegrationStatus.FAILED
                event.retry_count += 1
                event.error_message = str(exc)
                purchase_request.status = PurchaseRequestStatus.INTEGRATION_FAILED
                self.metrics.increment("integration_errors")
        await self.session.flush()
        return event

