import json
import logging
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models import AuditEvent
from app.config import settings

logger = logging.getLogger("healthcare_audit")

async def record_audit_event(
    db: AsyncSession,
    event_type: str,
    action: str,
    user_id: str = "Authorized User",
    target_entity: Optional[str] = None,
    target_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
) -> AuditEvent:
    """
    Persist an immutable audit log entry into SQLite.
    Required by HIPAA Security Rule 45 CFR § 164.312(b).
    """
    details_str = json.dumps(details or {})
    event = AuditEvent(
        event_type=event_type,
        user_id=user_id,
        action=action,
        target_entity=target_entity,
        target_id=target_id,
        details_json=details_str,
        model_version=settings.OLLAMA_MODEL,
        kb_version=settings.KB_VERSION
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

    logger.info(
        f"[AUDIT] Event={event_type} Action='{action}' Entity={target_entity}:{target_id} "
        f"User={user_id} Model={settings.OLLAMA_MODEL}"
    )
    return event
