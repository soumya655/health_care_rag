from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from app.agents.security_agent import SecurityPrivacyAgent
from app.rag.retriever import retriever

router = APIRouter(prefix="/privacy", tags=["Privacy Analysis"])

@router.post("/analyze")
async def analyze_privacy(payload: Dict[str, Any]):
    """
    Dedicated healthcare privacy analysis covering HIPAA 18 direct identifiers,
    consent directives, data minimization, and 42 CFR Part 2.
    """
    statement = payload.get("statement", "")
    if not statement.strip():
        raise HTTPException(status_code=400, detail="Statement cannot be empty.")

    rag_res = retriever.retrieve_evidence(
        query=f"privacy phi consent minimization retention de-identification {statement}",
        top_k=4,
        target_categories=["Privacy"]
    )

    analysis = await SecurityPrivacyAgent.analyze_requirement(
        statement=statement,
        evidence=rag_res["evidence_text"]
    )

    return {
        "statement": statement,
        "privacy_controls": analysis.get("privacy_controls", []),
        "phi_sensitivity_level": analysis.get("phi_sensitivity_level", "Medium"),
        "vulnerabilities": analysis.get("vulnerabilities", []),
        "citations": rag_res["citations"]
    }
