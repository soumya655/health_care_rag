from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import Requirement, AnalysisResult
from app.agents.quality_agent import QualityValidationAgent
from app.agents.conflict_agent import ConflictDetectionAgent
from app.rag.retriever import retriever

router = APIRouter(prefix="/analysis", tags=["Requirements Analysis"])

@router.post("/quality")
async def analyze_requirement_quality(payload: Dict[str, Any]):
    """
    Evaluates a requirement for ambiguity, incompleteness, and ISO 29148 testability defects.
    """
    statement = payload.get("statement", "")
    if not statement.strip():
        raise HTTPException(status_code=400, detail="Statement cannot be empty.")

    rag_res = retriever.retrieve_evidence(query=statement, top_k=3)
    result = await QualityValidationAgent.analyze_quality(
        statement=statement,
        evidence=rag_res["evidence_text"]
    )
    return {
        "statement": statement,
        "quality_score": result["quality_score"],
        "testability": result["testability"],
        "quality_warnings": result["quality_warnings"],
        "clarification_questions": result["clarification_questions"],
        "suggested_correction": result["suggested_correction"],
        "citations": rag_res["citations"]
    }

@router.post("/conflicts")
async def analyze_conflicts(payload: Dict[str, Any], db: AsyncSession = Depends(get_db)):
    """
    Checks whether a candidate statement contradicts any existing requirements.
    """
    statement = payload.get("statement", "")
    if not statement.strip():
        raise HTTPException(status_code=400, detail="Statement cannot be empty.")

    # Fetch existing requirements
    stmt = select(Requirement).limit(20)
    existing_reqs = (await db.execute(stmt)).scalars().all()
    existing_dicts = [
        {"id": r.id, "statement": r.statement}
        for r in existing_reqs
    ]

    conflicts = await ConflictDetectionAgent.check_conflicts(
        new_requirement=statement,
        existing_requirements=existing_dicts
    )

    return conflicts
