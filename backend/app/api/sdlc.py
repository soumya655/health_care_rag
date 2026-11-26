import json
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import SDLCRecommendation, SDLCWorkflow
from app.schemas import SDLCFactorInput, SDLCRecommendationOut
from app.agents.sdlc_agent import sdlc_engine
from app.services.llm_service import llm_service
from app.utils.audit_logger import record_audit_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sdlc", tags=["SDLC Decision Engine"])

@router.post("/derive-factors")
async def derive_factors_from_text(payload: Dict[str, str]):
    """
    Analyzes project description text and derives the 14 standardized SDLC factors (1-5 scale).
    """
    description = payload.get("description", "")
    if not description.strip():
        raise HTTPException(status_code=400, detail="Description cannot be empty.")

    system = (
        "You are a Healthcare Systems Engineering Analyst. "
        "Analyze this project description and derive integer ratings (1 to 5) for each project factor:\n"
        "- requirement_stability (1=volatile, 5=frozen)\n"
        "- regulatory_criticality (1=none, 5=FDA Class III / strict HIPAA)\n"
        "- patient_safety_implications (1=none, 5=life-critical)\n"
        "- security_risk (1=low, 5=massive ePHI database)\n"
        "- project_complexity (1=simple, 5=complex multi-system)\n"
        "- system_size (1=small, 5=large hospital enterprise)\n"
        "- legacy_dependence (1=greenfield, 5=heavy legacy HL7 mainframes)\n"
        "- expected_change_frequency (1=rare, 5=daily/weekly)\n"
        "- need_continuous_delivery (1=infrequent releases, 5=continuous CI/CD)\n"
        "- stakeholder_availability (1=unavailable, 5=active clinical co-designers)\n"
        "- testing_rigor (1=basic, 5=formal mathematical / regulatory V&V)\n"
        "- documentation_rigor (1=light, 5=exhaustive FDA DHF/PMA)\n"
        "- failure_consequences (1=minor glitch, 5=fatal patient injury / massive fines)\n"
        "- formal_verification_need (1=low, 5=statutory requirement)\n"
        "OUTPUT ONLY A JSON OBJECT with these exact keys and integer values from 1 to 5."
    )

    fallback = {
        "requirement_stability": 2,
        "regulatory_criticality": 5,
        "patient_safety_implications": 5,
        "security_risk": 5,
        "project_complexity": 4,
        "system_size": 4,
        "legacy_dependence": 3,
        "expected_change_frequency": 4,
        "need_continuous_delivery": 4,
        "stakeholder_availability": 3,
        "testing_rigor": 5,
        "documentation_rigor": 5,
        "failure_consequences": 5,
        "formal_verification_need": 5
    }

    derived = await llm_service.generate_json(
        prompt=f"Project Description:\n{description}",
        system_prompt=system,
        expected_keys=["regulatory_criticality", "patient_safety_implications"],
        fallback=fallback
    )

    return derived

@router.post("/recommend", response_model=SDLCRecommendationOut)
async def recommend_sdlc(
    factors: SDLCFactorInput,
    db: AsyncSession = Depends(get_db)
):
    """
    Calculates deterministic MCDA scores, ranks candidate SDLC models,
    generates Qwen clinical rationale, and produces a project-specific workflow.
    """
    factors_dict = factors.dict()
    project_name = factors_dict.pop("project_name", "Healthcare Project")

    rec = await sdlc_engine.generate_recommendation_and_workflow(
        project_name=project_name,
        factors=factors_dict
    )

    # Persist recommendation
    db_rec = SDLCRecommendation(
        project_name=project_name,
        derived_factors=json.dumps(factors_dict),
        ranked_models=json.dumps(rec["ranked_models"]),
        recommended_model=rec["recommended_model"],
        rationale=rec["llm_explanation"]
    )
    db.add(db_rec)
    await db.commit()
    await db.refresh(db_rec)

    # Persist workflow
    db_workflow = SDLCWorkflow(
        sdlc_recommendation_id=db_rec.id,
        model_name=rec["recommended_model"],
        phases_json=json.dumps(rec["recommended_workflow_phases"]),
        gates_json=json.dumps([p.get("human_approval_gate", "") for p in rec["recommended_workflow_phases"]])
    )
    db.add(db_workflow)
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="SDLC_RECOMMENDED",
        action=f"Recommended {rec['recommended_model']} for {project_name}",
        target_entity="SDLCRecommendation",
        target_id=str(db_rec.id)
    )

    return SDLCRecommendationOut(
        project_name=project_name,
        derived_factors=factors_dict,
        ranked_models=rec["ranked_models"],
        recommended_model=rec["recommended_model"],
        deterministic_rationale=rec["deterministic_rationale"],
        llm_explanation=rec["llm_explanation"],
        recommended_workflow_phases=rec["recommended_workflow_phases"]
    )

@router.get("/latest")
async def get_latest_sdlc_recommendation(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(SDLCRecommendation)
        .order_by(SDLCRecommendation.created_at.desc())
        .limit(1)
    )
    res = await db.execute(stmt)
    rec = res.scalars().first()
    if not rec:
        # Default baseline recommendation
        default_factors = {
            "requirement_stability": 3,
            "regulatory_criticality": 3,
            "patient_safety_implications": 3,
            "security_risk": 3,
            "project_complexity": 3,
            "system_size": 3,
            "legacy_dependence": 2,
            "expected_change_frequency": 3,
            "need_continuous_delivery": 3,
            "stakeholder_availability": 3,
            "testing_rigor": 3,
            "documentation_rigor": 3,
            "failure_consequences": 3,
            "formal_verification_need": 3,
        }
        res = await sdlc_engine.generate_recommendation_and_workflow(
            project_name="Electronic Health Records Access Control Platform",
            factors=default_factors,
            project_type="clinical_informatics",
        )
        return res

    wf_stmt = (
        select(SDLCWorkflow)
        .where(SDLCWorkflow.sdlc_recommendation_id == rec.id)
        .order_by(SDLCWorkflow.created_at.desc())
        .limit(1)
    )
    wf_res = await db.execute(wf_stmt)
    wf = wf_res.scalars().first()
    phases = json.loads(wf.phases_json) if wf and wf.phases_json else []
    factors_dict = json.loads(rec.derived_factors)
    ranked_models = json.loads(rec.ranked_models)
    top_model = ranked_models[0] if ranked_models else {"model_name": rec.recommended_model, "score": 0}
    deterministic_rationale = (
        f"Deterministic MCDA scoring evaluated project factors across 6 SDLC archetypes. "
        f"Selected {top_model.get('model_name', rec.recommended_model)} with a deterministic score of {top_model.get('score', 0)}%."
    )

    return {
        "project_name": rec.project_name,
        "derived_factors": factors_dict,
        "ranked_models": ranked_models,
        "recommended_model": rec.recommended_model,
        "deterministic_rationale": deterministic_rationale,
        "llm_explanation": rec.rationale,
        "rationale": rec.rationale,
        "recommended_workflow_phases": phases,
        "created_at": rec.created_at
    }
