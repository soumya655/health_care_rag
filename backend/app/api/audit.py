import json
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import AuditEvent
from app.schemas import AuditEventOut

router = APIRouter(prefix="/audit", tags=["Audit Log"])

@router.get("", response_model=List[AuditEventOut])
async def list_audit_events(
    event_type: str = Query(None),
    limit: int = Query(50, le=200),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves chronological, tamper-evident audit logs supporting forensic reconstruction.
    """
    stmt = select(AuditEvent).order_by(AuditEvent.timestamp.desc())
    if event_type:
        stmt = stmt.where(AuditEvent.event_type == event_type)
    stmt = stmt.limit(limit)

    res = await db.execute(stmt)
    events = res.scalars().all()

    return [
        AuditEventOut(
            id=e.id,
            event_type=e.event_type,
            user_id=e.user_id,
            action=e.action,
            target_entity=e.target_entity,
            target_id=e.target_id,
            details_json=json.loads(e.details_json or "{}"),
            model_version=e.model_version,
            kb_version=e.kb_version,
            timestamp=e.timestamp
        )
        for e in events
    ]
