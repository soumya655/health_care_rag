from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from app.agents.compliance_agent import ComplianceAgent
from app.rag.retriever import retriever

router = APIRouter(prefix="/compliance", tags=["Compliance Analysis"])

@router.post("/analyze")
async def analyze_compliance(payload: Dict[str, Any]):
    """
    Dedicated regulatory compliance analysis mapping statements to HIPAA, HITECH,
    FDA SaMD, and HL7/FHIR Cures Act specifications.
    """
    statement = payload.get("statement", "")
    if not statement.strip():
        raise HTTPException(status_code=400, detail="Statement cannot be empty.")

    rag_res = retriever.retrieve_evidence(
        query=f"compliance hipaa regulation fda hitech audit {statement}",
        top_k=4,
        target_categories=["Compliance"]
    )

    analysis = await ComplianceAgent.evaluate_compliance(
        statement=statement,
        evidence=rag_res["evidence_text"]
    )

    return {
        "statement": statement,
        "applicable_regulations": analysis.get("applicable_regulations", []),
        "compliance_status": analysis.get("compliance_status", "Partial"),
        "compliance_gaps": analysis.get("compliance_gaps", []),
        "audit_checkpoints": analysis.get("audit_checkpoints", []),
        "human_approval_required": analysis.get("human_approval_required", True),
        "legal_disclaimer": analysis.get("legal_disclaimer", "Advisory analysis only."),
        "citations": rag_res["citations"]
    }
