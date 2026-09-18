import datetime
import json
import logging
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import Requirement, RequirementVersion, ApprovalRequest
from app.schemas import ApprovalOut, ApprovalActionRequest, ApprovalModifyRequest
from app.utils.audit_logger import record_audit_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/approvals", tags=["Human-in-the-Loop Approvals"])

@router.get("", response_model=List[Dict[str, Any]])
async def list_pending_approvals(db: AsyncSession = Depends(get_db)):
    """
    Retrieves all requirements and artifacts currently awaiting human approval or review.
    """
    stmt = (
        select(Requirement)
        .where(Requirement.approval_status.in_(["Draft", "Under Review", "Needs Clarification"]))
        .order_by(Requirement.id.asc())
    )
    res = await db.execute(stmt)
    reqs = res.scalars().all()

    return [
        {
            "id": f"APP-{r.id}",
            "entity_type": "Requirement",
            "entity_id": r.id,
            "title": r.title,
            "statement": r.statement,
            "category": r.category,
            "priority": r.priority,
            "status": r.approval_status,
            "confidence": r.confidence,
            "requested_at": r.created_at
        }
        for r in reqs
    ]

@router.post("/{requirement_id}/approve")
async def approve_requirement(
    requirement_id: str,
    action: ApprovalActionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Authorizes and baselines a requirement (Human-in-the-loop sign-off).
    """
    clean_id = requirement_id.replace("APP-", "")
    stmt = select(Requirement).where(Requirement.id == clean_id)
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail=f"Requirement {clean_id} not found.")

    req.approval_status = "Approved"

    # Save version record
    v = RequirementVersion(
        requirement_id=clean_id,
        version_number=2,
        changes_summary=f"Formally approved by {action.reviewer_id}. Notes: {action.review_notes or 'None'}",
        snapshot_json=json.dumps({"status": "Approved", "reviewer": action.reviewer_id}),
        updated_by=action.reviewer_id
    )
    db.add(v)
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="REQ_APPROVED",
        action=f"Approved requirement {clean_id}",
        user_id=action.reviewer_id,
        target_entity="Requirement",
        target_id=clean_id,
        details={"notes": action.review_notes}
    )

    return {"status": "success", "requirement_id": clean_id, "approval_status": "Approved"}

@router.post("/{requirement_id}/reject")
async def reject_requirement(
    requirement_id: str,
    action: ApprovalActionRequest,
    db: AsyncSession = Depends(get_db)
):
    clean_id = requirement_id.replace("APP-", "")
    stmt = select(Requirement).where(Requirement.id == clean_id)
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail=f"Requirement {clean_id} not found.")

    req.approval_status = "Rejected"
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="REQ_REJECTED",
        action=f"Rejected requirement {clean_id}",
        user_id=action.reviewer_id,
        target_entity="Requirement",
        target_id=clean_id,
        details={"notes": action.review_notes}
    )

    return {"status": "success", "requirement_id": clean_id, "approval_status": "Rejected"}

@router.post("/{requirement_id}/modify")
async def modify_requirement_approval(
    requirement_id: str,
    action: ApprovalModifyRequest,
    db: AsyncSession = Depends(get_db)
):
    clean_id = requirement_id.replace("APP-", "")
    stmt = select(Requirement).where(Requirement.id == clean_id)
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail=f"Requirement {clean_id} not found.")

    # Apply modifications
    mod_data = action.modified_data
    if "statement" in mod_data:
        req.statement = mod_data["statement"]
    if "title" in mod_data:
        req.title = mod_data["title"]
    if "priority" in mod_data:
        req.priority = mod_data["priority"]

    req.approval_status = "Approved"

    v = RequirementVersion(
        requirement_id=clean_id,
        version_number=2,
        changes_summary=f"Modified and approved by {action.reviewer_id}: {action.review_notes}",
        snapshot_json=json.dumps(mod_data),
        updated_by=action.reviewer_id
    )
    db.add(v)
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="REQ_MODIFIED_AND_APPROVED",
        action=f"Modified and approved requirement {clean_id}",
        user_id=action.reviewer_id,
        target_entity="Requirement",
        target_id=clean_id,
        details={"notes": action.review_notes, "modifications": mod_data}
    )

    return {"status": "success", "requirement_id": clean_id, "approval_status": "Approved"}

@router.post("/{requirement_id}/regenerate")
async def regenerate_requirement(
    requirement_id: str,
    action: ApprovalActionRequest,
    db: AsyncSession = Depends(get_db)
):
    clean_id = requirement_id.replace("APP-", "")
    stmt = select(Requirement).where(Requirement.id == clean_id)
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail=f"Requirement {clean_id} not found.")

    req.approval_status = "Needs Clarification"
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="REQ_REGENERATION_REQUESTED",
        action=f"Clarification / regeneration requested for {clean_id}",
        user_id=action.reviewer_id,
        target_entity="Requirement",
        target_id=clean_id,
        details={"feedback": action.review_notes}
    )

    return {
        "status": "success",
        "requirement_id": clean_id,
        "approval_status": "Needs Clarification",
        "message": "Requirement routed back for clarification and refinement."
    }
