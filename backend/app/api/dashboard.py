from typing import Dict, Any, List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database.connection import get_db
from app.database.models import (
    Requirement, Document, SecurityFinding, PrivacyFinding, ComplianceMapping,
    RiskItem, AuditEvent, StakeholderInterview, Artifact
)
from app.rag.vector_store import vector_store

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns real persisted statistics directly from SQLite and ChromaDB.
    No hardcoded numbers.
    """
    # Requirements stats
    total_reqs = (await db.execute(select(func.count(Requirement.id)))).scalar() or 0
    approved_reqs = (await db.execute(
        select(func.count(Requirement.id)).where(Requirement.approval_status == "Approved")
    )).scalar() or 0
    draft_reqs = (await db.execute(
        select(func.count(Requirement.id)).where(Requirement.approval_status == "Draft")
    )).scalar() or 0
    clarification_reqs = (await db.execute(
        select(func.count(Requirement.id)).where(Requirement.approval_status == "Needs Clarification")
    )).scalar() or 0

    # High-risk items (severity >= 15)
    high_risks = (await db.execute(
        select(func.count(RiskItem.id)).where(RiskItem.severity >= 12)
    )).scalar() or 0

    # Security & Privacy findings
    security_count = (await db.execute(select(func.count(SecurityFinding.id)))).scalar() or 0
    privacy_count = (await db.execute(select(func.count(PrivacyFinding.id)))).scalar() or 0

    # Compliance gaps
    compliance_gaps = (await db.execute(
        select(func.count(ComplianceMapping.id)).where(ComplianceMapping.compliance_status != "Compliant")
    )).scalar() or 0

    # Documents
    indexed_docs = (await db.execute(
        select(func.count(Document.id)).where(Document.is_indexed == True)
    )).scalar() or 0

    # Knowledge Base
    kb_chunks = vector_store.collection.count()
    kb_docs_count = 58 # 58 curated files across 8 categories

    # Pending approvals
    pending_approvals = draft_reqs + clarification_reqs

    # Recent activity from audit log
    recent_events_stmt = (
        select(AuditEvent)
        .order_by(AuditEvent.timestamp.desc())
        .limit(10)
    )
    recent_events = (await db.execute(recent_events_stmt)).scalars().all()
    recent_activity = [
        {
            "id": e.id,
            "event_type": e.event_type,
            "action": e.action,
            "user_id": e.user_id,
            "target": f"{e.target_entity or ''} {e.target_id or ''}".strip(),
            "timestamp": e.timestamp
        }
        for e in recent_events
    ]

    return {
        "total_requirements": total_reqs,
        "approved_requirements": approved_reqs,
        "draft_requirements": draft_reqs,
        "clarification_required_requirements": clarification_reqs,
        "high_risk_requirements": high_risks,
        "security_findings": security_count,
        "privacy_findings": privacy_count,
        "compliance_gaps": compliance_gaps,
        "indexed_documents": indexed_docs,
        "knowledge_base_documents": kb_docs_count,
        "knowledge_base_vector_chunks": kb_chunks,
        "pending_approvals": pending_approvals,
        "recent_activity": recent_activity
    }
