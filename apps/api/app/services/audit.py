from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.models.user import User


async def create_audit_log(
    session: AsyncSession,
    actor: User,
    entity_type: str,
    entity_id: str,
    action: str,
    previous_state: dict | None,
    new_state: dict | None,
    metadata: dict | None = None,
) -> AuditLog:
    log = AuditLog(
        user_id=actor.id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        previous_state=previous_state,
        new_state=new_state,
        metadata_json=metadata,
    )
    session.add(log)
    await session.flush()
    return log

