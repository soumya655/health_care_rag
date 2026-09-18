import uuid
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import RiskItem
from app.agents.risk_agent import RiskAnalysisAgent
from app.rag.retriever import retriever
from app.utils.audit_logger import record_audit_event

router = APIRouter(prefix="/risk", tags=["Risk Analysis"])

@router.post("/analyze")
async def analyze_risk(
    payload: Dict[str, Any],
    persist: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """
    Evaluates hazards across 10 healthcare domains and calculates deterministic severity (1-25).
    """
    statement = payload.get("statement", "")
    req_id = payload.get("requirement_id")
    if not statement.strip():
        raise HTTPException(status_code=400, detail="Statement cannot be empty.")

    rag_res = retriever.retrieve_evidence(
        query=f"risk patient safety hazard vulnerability {statement}",
        top_k=3,
        target_categories=["Healthcare", "Security"]
    )

    analysis = await RiskAnalysisAgent.assess_risks(
        statement=statement,
        evidence=rag_res["evidence_text"]
    )

    risks = analysis.get("identified_risks", [])

    if persist and risks:
        for r in risks:
            risk_id = f"RSK-{uuid.uuid4().hex[:6].upper()}"
            db_item = RiskItem(
                id=risk_id,
                requirement_id=req_id,
                category=r.get("category", "Patient Safety"),
                description=r.get("description", ""),
                likelihood=r.get("likelihood", 3),
                impact=r.get("impact", 3),
                severity=r.get("severity", 9),
                mitigation=r.get("mitigation", ""),
                owner=r.get("owner", "Clinical Safety Officer"),
                status="Open"
            )
            db.add(db_item)
            r["risk_id"] = risk_id
        await db.commit()

    return {
        "statement": statement,
        "identified_risks": risks,
        "citations": rag_res["citations"]
    }

@router.get("/register", response_model=List[Dict[str, Any]])
async def get_risk_register(db: AsyncSession = Depends(get_db)):
    """
    Retrieves the persisted enterprise healthcare risk register.
    """
    stmt = select(RiskItem).order_by(RiskItem.severity.desc())
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [
        {
            "risk_id": r.id,
            "requirement_id": r.requirement_id,
            "category": r.category,
            "description": r.description,
            "likelihood": r.likelihood,
            "impact": r.impact,
            "severity": r.severity,
            "mitigation": r.mitigation,
            "owner": r.owner,
            "status": r.status,
            "timestamp": r.timestamp
        }
        for r in items
    ]
