import uuid
import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import Requirement, Artifact
from app.schemas import ArtifactOut, ArtifactGenerateRequest
from app.agents.documentation_agent import documentation_agent
from app.utils.audit_logger import record_audit_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/artifacts", tags=["Artifacts Generation"])

async def _fetch_requirements(db: AsyncSession, req_ids: Optional[List[str]]) -> List[Dict[str, Any]]:
    stmt = select(Requirement)
    if req_ids:
        stmt = stmt.where(Requirement.id.in_(req_ids))
    else:
        stmt = stmt.limit(20)
    res = await db.execute(stmt)
    reqs = res.scalars().all()
    import json
    return [
        {
            "id": r.id,
            "title": r.title,
            "statement": r.statement,
            "description": r.description,
            "category": r.category,
            "categories": json.loads(r.categories or "[]"),
            "source_stakeholder": r.source_stakeholder,
            "priority": r.priority,
            "confidence": r.confidence,
            "business_justification": r.business_justification,
            "security_controls": json.loads(r.security_controls or "[]"),
            "applicable_regulations": json.loads(r.applicable_regulations or "[]"),
            "acceptance_criteria": json.loads(r.acceptance_criteria or "[]"),
            "approval_status": r.approval_status
        }
        for r in reqs
    ]

@router.post("/srs", response_model=ArtifactOut)
async def generate_srs(payload: ArtifactGenerateRequest, db: AsyncSession = Depends(get_db)):
    reqs = await _fetch_requirements(db, payload.requirement_ids)
    if not reqs:
        # Create a default requirement if empty
        reqs = [{
            "id": "REQ-001",
            "title": "Clinical EHR Access Authorization",
            "statement": "The system SHALL restrict access to patient records to authorized treating clinicians.",
            "category": "Security",
            "categories": ["Security", "Functional"],
            "source_stakeholder": "Doctor",
            "priority": "High",
            "confidence": 0.92,
            "business_justification": "Ensures HIPAA compliance and patient privacy",
            "security_controls": ["RBAC", "Break-Glass"],
            "applicable_regulations": ["HIPAA 45 CFR § 164.312(a)(1)"],
            "acceptance_criteria": ["Given unauthorized doctor, when opening chart, access denied."],
            "approval_status": "Draft"
        }]

    title = payload.title or "Software Requirements Specification (SRS) - Healthcare System"
    scope = payload.scope_description or "Enterprise Electronic Health Record and Patient Portal Services"

    srs_content = await documentation_agent.generate_srs(
        project_title=title,
        scope=scope,
        requirements=reqs
    )

    art_id = f"ART-SRS-{uuid.uuid4().hex[:6].upper()}"
    artifact = Artifact(
        id=art_id,
        artifact_type="SRS",
        title=title,
        content=srs_content,
        version="1.0"
    )
    db.add(artifact)
    await db.commit()
    await db.refresh(artifact)

    await record_audit_event(
        db=db,
        event_type="ARTIFACT_GENERATED",
        action=f"Generated SRS document ({art_id})",
        target_entity="Artifact",
        target_id=art_id
    )

    return ArtifactOut(
        id=artifact.id,
        artifact_type=artifact.artifact_type,
        title=artifact.title,
        content=artifact.content,
        version=artifact.version,
        created_at=artifact.created_at
    )

@router.post("/user-stories", response_model=ArtifactOut)
async def generate_user_stories(payload: ArtifactGenerateRequest, db: AsyncSession = Depends(get_db)):
    reqs = await _fetch_requirements(db, payload.requirement_ids)
    stories_content = await documentation_agent.generate_user_stories(reqs)

    art_id = f"ART-US-{uuid.uuid4().hex[:6].upper()}"
    artifact = Artifact(
        id=art_id,
        artifact_type="UserStories",
        title=payload.title or "Healthcare Agile User Stories & Gherkin Scenarios",
        content=stories_content,
        version="1.0"
    )
    db.add(artifact)
    await db.commit()
    await db.refresh(artifact)

    return ArtifactOut(
        id=artifact.id,
        artifact_type=artifact.artifact_type,
        title=artifact.title,
        content=artifact.content,
        version=artifact.version,
        created_at=artifact.created_at
    )

@router.post("/use-cases", response_model=ArtifactOut)
async def generate_use_cases(payload: ArtifactGenerateRequest, db: AsyncSession = Depends(get_db)):
    reqs = await _fetch_requirements(db, payload.requirement_ids)
    use_cases_content = await documentation_agent.generate_use_cases(reqs)

    art_id = f"ART-UC-{uuid.uuid4().hex[:6].upper()}"
    artifact = Artifact(
        id=art_id,
        artifact_type="UseCases",
        title=payload.title or "Clinical Use Case Specifications",
        content=use_cases_content,
        version="1.0"
    )
    db.add(artifact)
    await db.commit()
    await db.refresh(artifact)

    return ArtifactOut(
        id=artifact.id,
        artifact_type=artifact.artifact_type,
        title=artifact.title,
        content=artifact.content,
        version=artifact.version,
        created_at=artifact.created_at
    )

@router.post("/traceability", response_model=ArtifactOut)
async def generate_traceability(payload: ArtifactGenerateRequest, db: AsyncSession = Depends(get_db)):
    reqs = await _fetch_requirements(db, payload.requirement_ids)
    rtm_content = await documentation_agent.generate_traceability_matrix(reqs)

    art_id = f"ART-RTM-{uuid.uuid4().hex[:6].upper()}"
    artifact = Artifact(
        id=art_id,
        artifact_type="TraceabilityMatrix",
        title=payload.title or "Requirements Traceability Matrix (RTM)",
        content=rtm_content,
        version="1.0"
    )
    db.add(artifact)
    await db.commit()
    await db.refresh(artifact)

    return ArtifactOut(
        id=artifact.id,
        artifact_type=artifact.artifact_type,
        title=artifact.title,
        content=artifact.content,
        version=artifact.version,
        created_at=artifact.created_at
    )

@router.get("", response_model=List[ArtifactOut])
async def list_artifacts(db: AsyncSession = Depends(get_db)):
    stmt = select(Artifact).order_by(Artifact.created_at.desc())
    res = await db.execute(stmt)
    artifacts = res.scalars().all()
    return [
        ArtifactOut(
            id=a.id,
            artifact_type=a.artifact_type,
            title=a.title,
            content=a.content,
            version=a.version,
            created_at=a.created_at
        )
        for a in artifacts
    ]

@router.get("/{artifact_id}", response_model=ArtifactOut)
async def get_artifact(artifact_id: str, db: AsyncSession = Depends(get_db)):
    stmt = select(Artifact).where(Artifact.id == artifact_id)
    res = await db.execute(stmt)
    art = res.scalars().first()
    if not art:
        raise HTTPException(status_code=404, detail="Artifact not found.")
    return ArtifactOut(
        id=art.id,
        artifact_type=art.artifact_type,
        title=art.title,
        content=art.content,
        version=art.version,
        created_at=art.created_at
    )
