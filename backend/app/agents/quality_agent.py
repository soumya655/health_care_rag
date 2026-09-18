import logging
import re
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class QualityValidationAgent:
    """
    Evaluates requirements against ISO 29148 quality attributes:
    ambiguity, incompleteness, inconsistency, lack of testability, missing actors,
    and unquantified performance terms.
    """

    WEAK_WORDS = [
        "quick", "fast", "efficient", "user-friendly", "timely", "appropriate",
        "adequate", "robust", "as soon as possible", "normally", "periodically",
        "sufficient", "easy", "intuitive", "reasonable"
    ]

    @classmethod
    async def analyze_quality(cls, statement: str, evidence: str = "") -> Dict[str, Any]:
        """
        Runs deterministic linguistic quality checks and Qwen semantic analysis.
        """
        warnings = []
        clarifications = []
        statement_lower = statement.lower()

        # Deterministic checks
        # 1. Weak word detection
        found_weak = [w for w in cls.WEAK_WORDS if re.search(r"\b" + re.escape(w) + r"\b", statement_lower)]
        if found_weak:
            warnings.append(f"Ambiguous qualitative adjectives detected: {', '.join(found_weak)}. Quantify with measurable bounds.")

        # 2. Missing RFC 2119 keyword
        if not re.search(r"\b(SHALL|MUST|REQUIRED)\b", statement):
            warnings.append("Lacks RFC 2119 normative precision keyword ('SHALL' or 'MUST').")
            clarifications.append("Should this requirement be framed as a mandatory 'The system SHALL...' directive?")

        # 3. Actor check
        actors = ["doctor", "physician", "nurse", "patient", "pharmacist", "admin", "system", "user", "clinician"]
        if not any(a in statement_lower for a in actors):
            warnings.append("Undefined actor: specify the exact clinical role or software service initiating the action.")
            clarifications.append("Which specific clinical or administrative user role initiates this workflow?")

        # 4. LLM semantic completeness and ambiguity analysis
        system = (
            "You are a Healthcare Requirements Quality & Verification Specialist. "
            "Analyze the given requirement for ambiguity, incompleteness, testability, and missing constraints. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"quality_score\": 0.0 to 1.0,\n"
            "  \"ambiguity_findings\": [\"...\"],\n"
            "  \"incompleteness_findings\": [\"...\"],\n"
            "  \"testability_assessment\": \"High\" | \"Moderate\" | \"Untestable as written\",\n"
            "  \"suggested_correction\": \"Re-phrased, unambiguous statement conforming to ISO 29148\",\n"
            "  \"clarification_questions\": [\"Targeted question to ask the stakeholder\"]\n"
            "}"
        )

        user_content = (
            f"Requirement: \"{statement}\"\n\n"
            f"=== CONTEXT ===\n{evidence[:800]}\n\n"
            "Evaluate completeness, ambiguity, testability, and suggest targeted clarification questions."
        )

        fallback = {
            "quality_score": 0.75,
            "ambiguity_findings": ["Specific authorization criteria require explicit role enumeration."],
            "incompleteness_findings": ["Exceptional handling and audit logging steps omitted."],
            "testability_assessment": "Moderate",
            "suggested_correction": f"The system SHALL enforce authorized access for: {statement}",
            "clarification_questions": [
                "What specific credentials or attributes verify authorization?",
                "What error alert or modal should display if access is denied?"
            ]
        }

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["quality_score", "clarification_questions"],
            fallback=fallback
        )

        all_clarifications = list(set(clarifications + result.get("clarification_questions", [])))
        all_warnings = list(set(warnings + result.get("ambiguity_findings", []) + result.get("incompleteness_findings", [])))

        return {
            "quality_score": result.get("quality_score", 0.80),
            "testability": result.get("testability_assessment", "Moderate"),
            "quality_warnings": all_warnings,
            "clarification_questions": all_clarifications,
            "suggested_correction": result.get("suggested_correction", statement)
        }
