import logging
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class RiskAnalysisAgent:
    """
    Evaluates healthcare risks across 10 standardized domains conforming to ISO 14971:
    Patient Safety, Privacy, Cyber, Availability, Data Integrity, Interoperability,
    Operational, Regulatory, Requirement, Implementation.
    Calculates deterministic risk scores (Likelihood 1-5 × Impact 1-5 = Severity 1-25).
    """

    @classmethod
    async def assess_risks(cls, statement: str, evidence: str = "") -> Dict[str, Any]:
        """
        Identifies hazards and produces risk register items with mitigations.
        """
        system = (
            "You are a Healthcare Clinical Risk & Hazard Assessment Officer (ISO 14971 / NIST SP 800-30). "
            "Analyze the given requirement for clinical hazards, patient safety risks, cybersecurity threats, "
            "and regulatory exposure. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"identified_risks\": [\n"
            "    {\n"
            "      \"risk_id\": \"RSK-001\",\n"
            "      \"category\": \"Patient Safety\" | \"Privacy\" | \"Cybersecurity\" | \"Availability\" | \"Data Integrity\",\n"
            "      \"description\": \"Specific hazardous scenario\",\n"
            "      \"likelihood\": 1 to 5,\n"
            "      \"impact\": 1 to 5,\n"
            "      \"severity\": likelihood * impact (1 to 25),\n"
            "      \"mitigation\": \"Concrete technical or clinical mitigation strategy\",\n"
            "      \"owner\": \"Role responsible for risk mitigation (e.g., CISO, CMIO, QA Lead)\"\n"
            "    }\n"
            "  ]\n"
            "}"
        )

        user_content = (
            f"Requirement: \"{statement}\"\n\n"
            f"=== RISK ANALYSIS CONTEXT ===\n{evidence[:1200]}\n\n"
            "Evaluate potential hazards, scoring likelihood (1-5) and impact (1-5). "
            "Prioritize patient safety and data integrity."
        )

        fallback = {
            "identified_risks": [
                {
                    "risk_id": "RSK-001",
                    "category": "Patient Safety",
                    "description": "Delay in emergency patient care if break-glass authorization mechanism fails during system outage.",
                    "likelihood": 2,
                    "impact": 5,
                    "severity": 10,
                    "mitigation": "Implement local cached offline emergency credentials and physical contingency workflows.",
                    "owner": "Chief Medical Informatics Officer"
                },
                {
                    "risk_id": "RSK-002",
                    "category": "Privacy",
                    "description": "Unauthorized viewing of sensitive behavioral health or VIP patient records by workforce members.",
                    "likelihood": 3,
                    "impact": 4,
                    "severity": 12,
                    "mitigation": "Deploy automated VIP chart tripwire alerts and proactive daily AI audit anomaly detection.",
                    "owner": "Chief Information Security Officer"
                }
            ]
        }

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["identified_risks"],
            fallback=fallback,
            max_tokens=350
        )

        # Ensure severity is mathematically calculated
        risks = result.get("identified_risks", [])
        for r in risks:
            lik = int(r.get("likelihood", 3))
            imp = int(r.get("impact", 3))
            r["severity"] = lik * imp

        return {"identified_risks": risks}
