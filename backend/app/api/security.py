from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from app.agents.security_agent import SecurityPrivacyAgent
from app.rag.retriever import retriever

router = APIRouter(prefix="/security", tags=["Security Analysis"])

@router.post("/analyze")
async def analyze_security(payload: Dict[str, Any]):
    """
    Dedicated healthcare security analysis for MFA, RBAC, break-glass, encryption, and audit logs.
    """
    statement = payload.get("statement", "")
    if not statement.strip():
        raise HTTPException(status_code=400, detail="Statement cannot be empty.")

    rag_res = retriever.retrieve_evidence(
        query=f"security authentication authorization break-glass encryption audit {statement}",
        top_k=4,
        target_categories=["Security"]
    )

    analysis = await SecurityPrivacyAgent.analyze_requirement(
        statement=statement,
        evidence=rag_res["evidence_text"]
    )

    return {
        "statement": statement,
        "security_controls": analysis.get("security_controls", []),
        "break_glass_applicable": analysis.get("break_glass_applicable", False),
        "vulnerabilities": analysis.get("vulnerabilities", []),
        "citations": rag_res["citations"]
    }
