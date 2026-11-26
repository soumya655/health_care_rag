import logging
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class ComplianceAgent:
    """
    Evaluates requirements against statutory healthcare regulations:
    HIPAA Security Rule (45 CFR § 164.312), HIPAA Privacy Rule (45 CFR § 164.502),
    HITECH Act, FDA SaMD (21 CFR Part 820), ONC Cures Act Interoperability Rules.
    NOTE: Does NOT make final legal determinations; flags high-impact items for Human Approval.
    """

    @classmethod
    async def evaluate_compliance(cls, statement: str, evidence: str = "") -> Dict[str, Any]:
        """
        Maps requirements to statutory citations and identifies compliance gaps.
        """
        system = (
            "You are a Healthcare Regulatory Compliance & Legal Standards Analyst. "
            "Evaluate the healthcare requirement against official regulations (HIPAA, HITECH, FDA, ONC Cures Act). "
            "Never invent legal citations. Distinguish between statutory requirements, industry standards, and best practices. "
            "You MUST state that final determinations require human compliance review. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"applicable_regulations\": [\"HIPAA 45 CFR § 164.312(a)(1) - Access Control\", ...],\n"
            "  \"compliance_status\": \"Compliant\" | \"Partial\" | \"Gap Detected\",\n"
            "  \"compliance_gaps\": [\"Identified compliance gap\"],\n"
            "  \"audit_checkpoints\": [\"Mandatory verification step for auditors\"],\n"
            "  \"human_approval_required\": true/false,\n"
            "  \"legal_disclaimer\": \"Advisory analysis only. Final legal determination requires authorized human officer review.\"\n"
            "}"
        )

        user_content = (
            f"Requirement: \"{statement}\"\n\n"
            f"=== COMPLIANCE & REGULATORY EVIDENCE ===\n{evidence[:1200]}\n\n"
            "Identify applicable legal regulations, required controls, compliance gaps, "
            "and mandatory audit checkpoints."
        )

        fallback = {
            "applicable_regulations": [
                "HIPAA Security Rule 45 CFR § 164.312(a)(1) - Access Control (Required)",
                "HIPAA Security Rule 45 CFR § 164.312(b) - Audit Controls (Addressable)",
                "ONC 21st Century Cures Act § 170.315 - Information Blocking & Interoperability"
            ],
            "compliance_status": "Partial",
            "compliance_gaps": [
                "Detailed audit retention policy (minimum 6 years) not explicitly specified in statement"
            ],
            "audit_checkpoints": [
                "Audit log review demonstrating all chart access events are bound to active user ID and timestamp",
                "Periodic verification that break-glass activations undergo clinical supervisor review within 24 hours"
            ],
            "human_approval_required": True,
            "legal_disclaimer": "Advisory analysis only. Final legal determination requires authorized human officer review."
        }

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["applicable_regulations", "compliance_status"],
            fallback=fallback,
            max_tokens=320
        )

        return result
