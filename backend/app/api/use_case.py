import asyncio
import json
import logging
import re
import uuid
from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.conflict_agent import ConflictDetectionAgent
from app.agents.documentation_agent import documentation_agent
from app.agents.extraction_agent import ExtractionAgent
from app.agents.risk_agent import RiskAnalysisAgent
from app.agents.sdlc_agent import sdlc_engine
from app.config import settings
from app.database.connection import get_db
from app.database.models import (
    Artifact,
    Requirement,
    RequirementVersion,
    RiskItem,
    SDLCRecommendation,
    SDLCWorkflow,
)
from app.schemas import (
    ArtifactOut,
    SDLCRecommendationOut,
    UseCaseAnalyzeRequest,
    UseCaseAnalyzeResponse,
    UseCaseProceedRequest,
    UseCaseProceedResponse,
)
from app.utils.audit_logger import record_audit_event
from app.utils.confidence import calculate_confidence

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/use-case", tags=["Use Case Workflow"])


async def _make_unique_id(desired_id: str, existing_ids: set) -> str:
    """Preserve category-prefixed IDs (FR-001, SEC-001, etc.) unless collision exists in DB."""
    if desired_id and desired_id not in existing_ids:
        existing_ids.add(desired_id)
        return desired_id

    m = re.match(r"^([A-Z]+-)(\d+)$", desired_id or "")
    prefix = m.group(1) if m else "REQ-"
    max_num = 0
    for eid in existing_ids:
        if eid.startswith(prefix) and eid[len(prefix):].isdigit():
            max_num = max(max_num, int(eid[len(prefix):]))
    new_id = f"{prefix}{max_num + 1:03d}"
    existing_ids.add(new_id)
    return new_id


@router.post("/analyze", response_model=UseCaseAnalyzeResponse)
async def analyze_use_case(
    request: UseCaseAnalyzeRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Step 1 -> Step 2:
    Semantically decomposes the use case into atomic, categorized requirements
    (FR, SEC, PR, NFR, IR, CR) using local Ollama qwen2.5:3b, attaches
    per-requirement ChromaDB RAG evidence, runs ISO 29148 ambiguity/parameter checks,
    and returns everything with verification_status='Pending' for human review.
    """
    use_case_text = request.use_case.strip()
    if len(use_case_text) < 5:
        raise HTTPException(status_code=400, detail="Please enter a descriptive use case.")

    stakeholder_role = request.stakeholder_role or "Doctor"
    project_title = (request.project_title or "").strip()
    if not project_title:
        first_sentence = use_case_text.split(".")[0].strip()
        project_title = (first_sentence[:72] + "...") if len(first_sentence) > 72 else first_sentence

    # 1. Semantic atomic decomposition + per-requirement ChromaDB RAG retrieval + ISO 29148 quality audit
    decomposed = await ExtractionAgent.decompose_use_case(
        use_case_text=use_case_text,
        stakeholder_role=stakeholder_role,
        source_document="Use Case Analyzer",
    )
    requirements = decomposed["requirements"]
    category_counts = decomposed["category_counts"]
    overview_citations = decomposed["overview_citations"]
    evidence_text = decomposed["evidence_text"]
    use_case_analysis = decomposed.get("use_case_analysis", {})
    coverage_analysis = decomposed.get("coverage_analysis", {})
    prioritized_clarifications = decomposed.get("prioritized_clarifications", [])

    # 2. Fast deterministic conflict check against existing DB requirements + deterministic risk summary
    # (Avoids extra serial Qwen round-trips on CPU during Step 1 while still flagging hazards & overlaps)
    existing_stmt = select(Requirement).limit(15)
    existing_reqs = (await db.execute(existing_stmt)).scalars().all()
    conflicts: Dict[str, Any] = {"has_conflict": False, "conflicts": []}
    if existing_reqs and len(requirements) <= 4:
        existing_dicts = [{"id": r.id, "statement": r.statement} for r in existing_reqs]
        conflicts = await ConflictDetectionAgent.check_conflicts(use_case_text[:500], existing_dicts)

    # Derive deterministic ISO 14971 risks directly from extracted Security/Privacy/NFR items
    identified_risks: List[Dict[str, Any]] = []
    if any(r["category"] == "Security" for r in requirements):
        identified_risks.append({
            "risk_id": "RSK-001",
            "category": "Cybersecurity",
            "description": "Unauthorized access or unlogged emergency break-glass override exposing ePHI.",
            "likelihood": 3,
            "impact": 5,
            "severity": 15,
            "mitigation": "Enforce RBAC, MFA, mandatory break-glass justification, and immutable audit logging.",
            "owner": "Chief Information Security Officer"
        })
    if any(r["category"] == "Privacy" for r in requirements):
        identified_risks.append({
            "risk_id": "RSK-002",
            "category": "Privacy",
            "description": "Disclosure of patient records without verified consent or outside authorized purpose.",
            "likelihood": 2,
            "impact": 5,
            "severity": 10,
            "mitigation": "Enforce patient privacy preferences and consent verification prior to data sharing.",
            "owner": "Privacy & Compliance Officer"
        })
    if any(r["category"] == "Non-Functional" for r in requirements):
        identified_risks.append({
            "risk_id": "RSK-003",
            "category": "Availability",
            "description": "Loss or prolonged unavailability of medical records during system failure or unconfigured backup/recovery.",
            "likelihood": 2,
            "impact": 5,
            "severity": 10,
            "mitigation": "Establish stakeholder-approved backup schedule, tested recovery procedures, and session timeout policies.",
            "owner": "SRE / Clinical Operations Lead"
        })
    risk_res: Dict[str, Any] = {"identified_risks": identified_risks}

    # 4. Aggregate quality & clarification insights across extracted requirements
    all_warnings: List[str] = []
    all_clarifications: List[str] = []
    for req in requirements:
        all_warnings.extend(req.get("ambiguity_notes", []))
        all_clarifications.extend(req.get("clarification_questions", []))

    all_warnings = list(dict.fromkeys(all_warnings))
    all_clarifications = list(dict.fromkeys(all_clarifications))

    # Deduplicated citations across per-requirement retrievals + overview
    cit_map: Dict[str, Dict[str, Any]] = {}
    for req in requirements:
        for ev in req.get("supporting_evidence", []):
            key = f"{ev.get('file_path', '')}::{ev.get('heading', '')}"
            if key not in cit_map or ev.get("similarity_score", 0) > cit_map[key].get("similarity_score", 0):
                cit_map[key] = ev
    for cit in overview_citations:
        key = f"{cit.get('file_path', '')}::{cit.get('heading', '')}"
        if key not in cit_map:
            cit_map[key] = cit
    merged_citations = sorted(cit_map.values(), key=lambda x: x.get("similarity_score", 0), reverse=True)[:8]

    confidence_info = calculate_confidence(
        retrieved_citations=merged_citations,
        query_length=len(use_case_text),
        extracted_items_count=len(requirements),
        validation_issues_count=min(3, len(all_warnings)),
        has_conflict=bool(conflicts.get("has_conflict", False)),
    )

    sec_controls = [r["statement"] for r in requirements if r["category"] == "Security"]
    priv_controls = [r["statement"] for r in requirements if r["category"] == "Privacy"]
    comp_regs = list(dict.fromkeys(
        reg for r in requirements for reg in r.get("applicable_regulations", [])
    ))

    await record_audit_event(
        db=db,
        event_type="USE_CASE_ANALYZED",
        action=f"Analyzed '{project_title[:55]}' into {len(requirements)} atomic requirements",
        user_id=stakeholder_role,
        target_entity="UseCase",
        target_id=project_title[:64],
        details={
            "requirements_count": len(requirements),
            "category_counts": category_counts,
            "citations_count": len(merged_citations),
            "confidence": confidence_info["overall_confidence"],
        },
    )

    return UseCaseAnalyzeResponse(
        project_title=project_title,
        use_case=use_case_text,
        stakeholder_role=stakeholder_role,
        requirements=requirements,
        category_counts=category_counts,
        citations=merged_citations,
        evidence_text=evidence_text,
        confidence=confidence_info,
        security_analysis={
            "security_controls": sec_controls,
            "privacy_controls": priv_controls,
        },
        compliance_analysis={
            "applicable_regulations": comp_regs,
            "legal_disclaimer": "Advisory grounding only. Final regulatory interpretations require Compliance Officer sign-off.",
        },
        risk_analysis=risk_res,
        quality_analysis={
            "quality_warnings": all_warnings,
            "clarification_questions": all_clarifications,
            "prioritized_clarifications": prioritized_clarifications,
        },
        conflict_analysis=conflicts,
        use_case_analysis=use_case_analysis,
        coverage_analysis=coverage_analysis,
        model_version=settings.OLLAMA_MODEL,
        kb_version=settings.KB_VERSION,
    )


@router.post("/proceed", response_model=UseCaseProceedResponse)
async def proceed_verified_use_case(
    request: UseCaseProceedRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Step 2 -> Step 3 & Step 4:
    Enforces that ONLY explicitly human-verified requirements proceed.
    Persists verified requirements to SQLite, generates the IEEE 830 / ISO 29148 SRS
    strictly from the verified requirements, and executes SDLC prediction.
    """
    # Strict verification gate: reject unverified items silently slipping into Approved
    verified_reqs = [
        r for r in request.verified_requirements
        if r.get("verification_status") == "Verified" and r.get("included", True) is not False
    ]
    if not verified_reqs:
        raise HTTPException(
            status_code=400,
            detail="Human verification required: mark at least one included requirement as 'Verified' before proceeding.",
        )

    stakeholder_role = request.stakeholder_role or "Doctor"
    existing_ids_res = await db.execute(select(Requirement.id))
    existing_ids = set(existing_ids_res.scalars().all())

    saved_ids: List[str] = []
    normalized_reqs: List[Dict[str, Any]] = []

    for req_data in verified_reqs:
        req_id = await _make_unique_id(str(req_data.get("id", "")), existing_ids)
        req_copy = dict(req_data)
        req_copy["id"] = req_id
        req_copy["approval_status"] = "Approved"
        req_copy["verification_status"] = "Verified"
        normalized_reqs.append(req_copy)

        new_req = Requirement(
            id=req_id,
            title=req_copy.get("title", "Verified Requirement")[:255],
            statement=req_copy.get("statement", ""),
            description=req_copy.get("source_statement") or req_copy.get("description", ""),
            category=req_copy.get("category", "Functional"),
            categories=json.dumps(req_copy.get("categories", [req_copy.get("category", "Functional")])),
            source_stakeholder=req_copy.get("source_stakeholder", stakeholder_role),
            source_document=req_copy.get("source_statement", "Use Case Verification Workbench")[:255],
            business_justification=req_copy.get("business_justification") or f"Verified by {stakeholder_role}; Method: {req_copy.get('verification_method', 'Test')}",
            priority=req_copy.get("priority", "High"),
            dependencies=json.dumps(req_copy.get("dependencies", [])),
            assumptions=json.dumps(req_copy.get("ambiguity_notes", []) or req_copy.get("assumptions", [])),
            acceptance_criteria=json.dumps(req_copy.get("acceptance_criteria", [])),
            applicable_regulations=json.dumps(req_copy.get("applicable_regulations", [])),
            security_controls=json.dumps(req_copy.get("security_controls", [])),
            privacy_controls=json.dumps(req_copy.get("privacy_controls", [])),
            risks=json.dumps(req_copy.get("risks", [])),
            confidence=float(req_copy.get("evidence_confidence") or req_copy.get("confidence", 0.85)),
            approval_status="Approved",
        )
        db.add(new_req)

        version = RequirementVersion(
            requirement_id=req_id,
            version_number=1,
            changes_summary=f"Human-verified & approved. {req_copy.get('reviewer_notes') or request.reviewer_notes or ''}".strip(),
            snapshot_json=json.dumps(req_copy),
            updated_by=stakeholder_role,
        )
        db.add(version)
        saved_ids.append(req_id)

    for r in (request.risks or [])[:5]:
        risk_id = f"RSK-{uuid.uuid4().hex[:6].upper()}"
        db.add(
            RiskItem(
                id=risk_id,
                requirement_id=saved_ids[0] if saved_ids else None,
                category=r.get("category", "Patient Safety"),
                description=r.get("description", ""),
                likelihood=int(r.get("likelihood", 3)),
                impact=int(r.get("impact", 3)),
                severity=int(r.get("severity", 9)),
                mitigation=r.get("mitigation", ""),
                owner=r.get("owner", "Clinical Safety Officer"),
                status="Open",
            )
        )

    await db.commit()

    # 2. Generate IEEE 830 / ISO 29148 SRS strictly from VERIFIED requirements
    # Collect per-requirement citations for IEEE Section 1.5
    cit_map: Dict[str, Dict[str, Any]] = {}
    for r in normalized_reqs:
        for ev in r.get("supporting_evidence", []):
            key = f"{ev.get('title', '')}::{ev.get('source', '')}"
            if key not in cit_map:
                cit_map[key] = ev
    for c in request.citations:
        key = f"{c.get('title', '')}::{c.get('source', '')}"
        if key not in cit_map:
            cit_map[key] = c
    all_citations = list(cit_map.values())

    req_summary_text = "\n".join(
        f"- [{r['id']}] ({r.get('category', 'Functional')}, {r.get('priority', 'High')}) {r.get('statement', '')}"
        for r in normalized_reqs
    )
    sdlc_input_description = (
        f"Project: {request.project_title}\n"
        f"Use Case Context:\n{request.use_case[:1200]}\n"
        f"Verified Requirements ({len(normalized_reqs)}):\n{req_summary_text[:1000]}"
    )

    # Run SRS generation and SDLC factor derivation sequentially so Ollama -np 1 doesn't contend, keeping prompts crisp
    srs_content = await documentation_agent.generate_ieee_srs(
        project_title=request.project_title,
        use_case=request.use_case,
        stakeholder_role=stakeholder_role,
        requirements=normalized_reqs,
        citations=all_citations,
        risks=request.risks,
    )

    factors_res = await sdlc_engine.derive_factors_from_description(sdlc_input_description)
    derived_factors = factors_res.get("derived_factors", {})
    project_type = factors_res.get("project_type", "clinical_informatics")

    art_id = f"ART-SRS-{uuid.uuid4().hex[:6].upper()}"
    srs_artifact = Artifact(
        id=art_id,
        artifact_type="SRS",
        title=f"IEEE SRS - {request.project_title}",
        content=srs_content,
        version="1.0",
    )
    db.add(srs_artifact)
    await db.commit()
    await db.refresh(srs_artifact)

    # 3. Deterministic MCDA + Qwen SDLC Prediction
    sdlc_rec = await sdlc_engine.generate_recommendation_and_workflow(
        project_name=request.project_title,
        factors=derived_factors,
        project_type=project_type,
    )

    db_rec = SDLCRecommendation(
        project_name=request.project_title,
        derived_factors=json.dumps(derived_factors),
        ranked_models=json.dumps(sdlc_rec["ranked_models"]),
        recommended_model=sdlc_rec["recommended_model"],
        rationale=sdlc_rec["llm_explanation"],
    )
    db.add(db_rec)
    await db.commit()
    await db.refresh(db_rec)

    db_workflow = SDLCWorkflow(
        sdlc_recommendation_id=db_rec.id,
        model_name=sdlc_rec["recommended_model"],
        phases_json=json.dumps(sdlc_rec["recommended_workflow_phases"]),
        gates_json=json.dumps([p.get("human_approval_gate", "") for p in sdlc_rec["recommended_workflow_phases"]]),
    )
    db.add(db_workflow)
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="SRS_AND_SDLC_GENERATED",
        action=f"Verified {len(saved_ids)} requirements, generated IEEE SRS ({art_id}), predicted {sdlc_rec['recommended_model']}",
        user_id=stakeholder_role,
        target_entity="Artifact",
        target_id=art_id,
        details={
            "verified_requirement_ids": saved_ids,
            "recommended_sdlc": sdlc_rec["recommended_model"],
        },
    )

    return UseCaseProceedResponse(
        verified_count=len(saved_ids),
        saved_requirement_ids=saved_ids,
        srs_artifact=ArtifactOut(
            id=srs_artifact.id,
            artifact_type=srs_artifact.artifact_type,
            title=srs_artifact.title,
            content=srs_artifact.content,
            version=srs_artifact.version,
            created_at=srs_artifact.created_at,
        ),
        sdlc_prediction=SDLCRecommendationOut(
            project_name=request.project_title,
            derived_factors=derived_factors,
            ranked_models=sdlc_rec["ranked_models"],
            recommended_model=sdlc_rec["recommended_model"],
            deterministic_rationale=sdlc_rec["deterministic_rationale"],
            llm_explanation=sdlc_rec["llm_explanation"],
            recommended_workflow_phases=sdlc_rec["recommended_workflow_phases"],
            project_type=sdlc_rec.get("project_type"),
            sensitivity_analysis=sdlc_rec.get("sensitivity_analysis"),
        ),
        model_version=settings.OLLAMA_MODEL,
        kb_version=settings.KB_VERSION,
    )
