import json
import uuid
import logging
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from app.database.connection import get_db
from app.database.models import (
    Requirement, RequirementVersion, RequirementRelationship,
    SecurityFinding, PrivacyFinding, ComplianceMapping, RiskItem
)
from app.schemas import RequirementCreate, RequirementUpdate, RequirementOut
from app.agents.extraction_agent import ExtractionAgent
from app.agents.classification_agent import ClassificationAgent
from app.agents.quality_agent import QualityValidationAgent
from app.agents.conflict_agent import ConflictDetectionAgent
from app.rag.retriever import retriever
from app.utils.audit_logger import record_audit_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/requirements", tags=["Requirements"])

@router.post("/extract", response_model=List[Dict[str, Any]])
async def extract_requirements(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Extracts structured requirements from input text or document passages.
    """
    text = payload.get("text", "")
    stakeholder = payload.get("stakeholder_role", "Doctor")
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    rag_res = retriever.retrieve_evidence(query=text, top_k=3)
    extracted = await ExtractionAgent.extract_from_text(
        text=text,
        evidence=rag_res["evidence_text"],
        stakeholder_role=stakeholder
    )

    # Persist extracted requirements
    existing_ids_res = await db.execute(select(Requirement.id))
    existing_ids = set(existing_ids_res.scalars().all())
    max_num = 0
    for eid in existing_ids:
        if eid.startswith("REQ-") and eid[4:].isdigit():
            max_num = max(max_num, int(eid[4:]))

    saved_records = []
    for req_data in extracted:
        req_id = req_data.get("id")
        if not req_id or req_id in existing_ids:
            max_num += 1
            req_id = f"REQ-{max_num:03d}"
            req_data["id"] = req_id
        existing_ids.add(req_id)

        # Multi-label classification
        cats = await ClassificationAgent.classify_requirement(req_data["statement"])
        req_data["categories"] = cats

        new_req = Requirement(
            id=req_id,
            title=req_data.get("title", "Clinical Requirement"),
            statement=req_data.get("statement", ""),
            description=req_data.get("description", ""),
            category=cats[0] if cats else "Functional",
            categories=json.dumps(cats),
            source_stakeholder=stakeholder,
            source_document="Direct Extraction",
            business_justification=req_data.get("business_justification", ""),
            priority=req_data.get("priority", "Medium"),
            dependencies=json.dumps(req_data.get("dependencies", [])),
            assumptions=json.dumps(req_data.get("assumptions", [])),
            acceptance_criteria=json.dumps(req_data.get("acceptance_criteria", [])),
            applicable_regulations=json.dumps(req_data.get("applicable_regulations", [])),
            security_controls=json.dumps(req_data.get("security_controls", [])),
            privacy_controls=json.dumps(req_data.get("privacy_controls", [])),
            risks=json.dumps(req_data.get("risks", [])),
            confidence=req_data.get("confidence", 0.88),
            approval_status="Draft"
        )
        db.add(new_req)

        # Version 1 snapshot
        v1 = RequirementVersion(
            requirement_id=req_id,
            version_number=1,
            changes_summary="Initial extraction",
            snapshot_json=json.dumps(req_data),
            updated_by="Extraction Agent"
        )
        db.add(v1)
        saved_records.append(req_data)

    await db.commit()

    return saved_records

@router.get("", response_model=List[RequirementOut])
async def list_requirements(
    category: Optional[str] = None,
    priority: Optional[str] = None,
    approval_status: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves all persisted requirements with multi-field filtering and full text search.
    """
    stmt = select(Requirement).order_by(Requirement.id.asc())

    if category and category != "All":
        stmt = stmt.where(Requirement.category == category)
    if priority and priority != "All":
        stmt = stmt.where(Requirement.priority == priority)
    if approval_status and approval_status != "All":
        stmt = stmt.where(Requirement.approval_status == approval_status)

    res = await db.execute(stmt)
    requirements = res.scalars().all()

    out = []
    for r in requirements:
        if search:
            q = search.lower()
            if q not in r.id.lower() and q not in r.title.lower() and q not in r.statement.lower():
                continue

        out.append(RequirementOut(
            id=r.id,
            title=r.title,
            statement=r.statement,
            description=r.description,
            category=r.category,
            categories=json.loads(r.categories or "[]"),
            source_stakeholder=r.source_stakeholder,
            source_document=r.source_document,
            business_justification=r.business_justification,
            priority=r.priority,
            dependencies=json.loads(r.dependencies or "[]"),
            assumptions=json.loads(r.assumptions or "[]"),
            acceptance_criteria=json.loads(r.acceptance_criteria or "[]"),
            applicable_regulations=json.loads(r.applicable_regulations or "[]"),
            security_controls=json.loads(r.security_controls or "[]"),
            privacy_controls=json.loads(r.privacy_controls or "[]"),
            risks=json.loads(r.risks or "[]"),
            confidence=r.confidence,
            approval_status=r.approval_status,
            created_at=r.created_at,
            updated_at=r.updated_at
        ))
    return out

@router.get("/{requirement_id}")
async def get_requirement_detail(requirement_id: str, db: AsyncSession = Depends(get_db)):
    """
    Retrieves complete requirement record including version history,
    security findings, compliance mappings, and risk items.
    """
    stmt = (
        select(Requirement)
        .where(Requirement.id == requirement_id)
        .options(
            selectinload(Requirement.versions),
            selectinload(Requirement.security_findings),
            selectinload(Requirement.privacy_findings),
            selectinload(Requirement.compliance_mappings),
            selectinload(Requirement.risk_items)
        )
    )
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail=f"Requirement {requirement_id} not found.")

    return {
        "id": req.id,
        "title": req.title,
        "statement": req.statement,
        "description": req.description,
        "category": req.category,
        "categories": json.loads(req.categories or "[]"),
        "source_stakeholder": req.source_stakeholder,
        "source_document": req.source_document,
        "business_justification": req.business_justification,
        "priority": req.priority,
        "dependencies": json.loads(req.dependencies or "[]"),
        "assumptions": json.loads(req.assumptions or "[]"),
        "acceptance_criteria": json.loads(req.acceptance_criteria or "[]"),
        "applicable_regulations": json.loads(req.applicable_regulations or "[]"),
        "security_controls": json.loads(req.security_controls or "[]"),
        "privacy_controls": json.loads(req.privacy_controls or "[]"),
        "risks": json.loads(req.risks or "[]"),
        "confidence": req.confidence,
        "approval_status": req.approval_status,
        "created_at": req.created_at,
        "updated_at": req.updated_at,
        "versions": [
            {
                "version_number": v.version_number,
                "changes_summary": v.changes_summary,
                "updated_by": v.updated_by,
                "timestamp": v.timestamp
            }
            for v in req.versions
        ],
        "security_findings": [
            {
                "finding_type": s.finding_type,
                "severity": s.severity,
                "description": s.description,
                "controls": json.loads(s.recommended_controls or "[]")
            }
            for s in req.security_findings
        ],
        "compliance_mappings": [
            {
                "regulation": c.regulation,
                "section": c.section,
                "control_title": c.control_title,
                "compliance_status": c.compliance_status,
                "gap": c.gap_description
            }
            for c in req.compliance_mappings
        ],
        "risk_items": [
            {
                "risk_id": r.id,
                "category": r.category,
                "description": r.description,
                "severity": r.severity,
                "mitigation": r.mitigation,
                "status": r.status
            }
            for r in req.risk_items
        ]
    }

@router.put("/{requirement_id}")
async def update_requirement(
    requirement_id: str,
    payload: RequirementUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Updates requirement and records a new version snapshot.
    """
    stmt = (
        select(Requirement)
        .where(Requirement.id == requirement_id)
        .options(selectinload(Requirement.versions))
    )
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found.")

    if payload.title is not None:
        req.title = payload.title
    if payload.statement is not None:
        req.statement = payload.statement
    if payload.description is not None:
        req.description = payload.description
    if payload.category is not None:
        req.category = payload.category
    if payload.categories is not None:
        req.categories = json.dumps(payload.categories)
    if payload.priority is not None:
        req.priority = payload.priority
    if payload.business_justification is not None:
        req.business_justification = payload.business_justification
    if payload.dependencies is not None:
        req.dependencies = json.dumps(payload.dependencies)
    if payload.assumptions is not None:
        req.assumptions = json.dumps(payload.assumptions)
    if payload.acceptance_criteria is not None:
        req.acceptance_criteria = json.dumps(payload.acceptance_criteria)
    if payload.applicable_regulations is not None:
        req.applicable_regulations = json.dumps(payload.applicable_regulations)
    if payload.security_controls is not None:
        req.security_controls = json.dumps(payload.security_controls)
    if payload.privacy_controls is not None:
        req.privacy_controls = json.dumps(payload.privacy_controls)
    if payload.risks is not None:
        req.risks = json.dumps(payload.risks)
    if payload.approval_status is not None:
        req.approval_status = payload.approval_status
    if payload.confidence is not None:
        req.confidence = payload.confidence

    # Bump version
    latest_version = max([v.version_number for v in req.versions], default=1)
    new_version = RequirementVersion(
        requirement_id=requirement_id,
        version_number=latest_version + 1,
        changes_summary=payload.change_summary or "User modified requirement fields",
        snapshot_json=json.dumps({
            "title": req.title,
            "statement": req.statement,
            "category": req.category,
            "priority": req.priority,
            "status": req.approval_status
        }),
        updated_by="Human Reviewer"
    )
    db.add(new_version)

    await db.commit()

    await record_audit_event(
        db=db,
        event_type="REQ_UPDATED",
        action=f"Updated {requirement_id} (Version {latest_version + 1})",
        target_entity="Requirement",
        target_id=requirement_id,
        details={"summary": payload.change_summary}
    )

    return {"status": "success", "requirement_id": requirement_id, "version": latest_version + 1}
