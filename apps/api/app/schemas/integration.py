from __future__ import annotations

from datetime import datetime

from app.schemas.common import MoneyModel


class IntegrationEventRead(MoneyModel):
    id: str
    source: str
    event_type: str
    payload: dict
    status: str
    retry_count: int
    error_message: str | None
    created_at: datetime
    processed_at: datetime | None


class IntegrationStatusSummary(MoneyModel):
    total: int
    failed: int
    pending: int
    processed: int
    events: list[IntegrationEventRead]


class SAPImportResponse(MoneyModel):
    imported: int
    request_ids: list[str]

