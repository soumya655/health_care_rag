import pytest
import asyncio
from app.services.llm_service import llm_service
from app.rag.retriever import retriever
from app.agents.sdlc_agent import sdlc_engine
from app.agents.classification_agent import ClassificationAgent
from app.agents.quality_agent import QualityValidationAgent
from app.ingestion.srs_parser import SRSSectionParser

@pytest.mark.asyncio
async def test_ollama_connectivity():
    health = await llm_service.check_health()
    assert health["available"] is True, f"Ollama not available: {health}"
    assert health["model_present"] is True, f"Qwen model not found: {health}"

@pytest.mark.asyncio
async def test_ollama_qwen_generation():
    res = await llm_service.generate_text(
        prompt="Reply with the exact word: HEALTHCARE",
        temperature=0.0
    )
    assert "HEALTHCARE" in res.upper()

def test_srs_section_parser():
    sample_text = """
# Enterprise Hospital Platform
## Section 3. Software Requirements Specification
REQ-AUTH-001: The system SHALL verify clinician credentials via MFA.
REQ-AUTH-002: The system SHALL log all ePHI chart views.
REQ-AUTH-003: The system SHALL support emergency break-glass override.
    """
    analysis = SRSSectionParser.analyze_document_structure(sample_text)
    assert analysis["has_srs_section"] is True
    assert analysis["srs_sections_count"] >= 1

def test_rag_retrieval():
    res = retriever.retrieve_evidence("emergency break-glass doctor access control", top_k=3)
    assert len(res["citations"]) > 0
    assert res["is_sufficient"] is True
    assert any("Break-Glass" in c["title"] or "Access" in c["title"] or "Security" in c["category"] for c in res["citations"])

@pytest.mark.asyncio
async def test_multi_label_classification():
    statement = "The system SHALL enforce multi-factor authentication for doctors and maintain an immutable HIPAA audit log."
    cats = await ClassificationAgent.classify_requirement(statement)
    assert "Security" in cats
    assert len(cats) >= 1

def test_deterministic_sdlc_scoring():
    factors = {
        "regulatory_criticality": 5,
        "patient_safety_implications": 5,
        "security_risk": 5,
        "formal_verification_need": 5,
        "documentation_rigor": 5,
        "testing_rigor": 5,
        "failure_consequences": 5,
        "requirement_stability": 2,
        "need_continuous_delivery": 4,
        "expected_change_frequency": 4,
        "legacy_dependence": 3
    }
    ranked = sdlc_engine.calculate_deterministic_scores(factors)
    assert len(ranked) == 6
    assert ranked[0]["rank"] == 1
    # Top model should be DevSecOps + V-Model
    assert "DevSecOps + V-Model" in ranked[0]["model_name"]
    assert ranked[0]["score"] > 80.0
