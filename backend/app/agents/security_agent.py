import logging
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class SecurityPrivacyAgent:
    """
    Analyzes healthcare security and privacy safeguards:
    - Authentication (MFA, Fast-tap, OAuth 2.0 PKCE)
    - Authorization (RBAC, ABAC, Treatment Census filters, Break-Glass emergency override)
    - Encryption (FIPS 140-3 AES-256 at rest, TLS 1.3 in transit, HSTS)
    - Audit Logging (IHE ATNA, RFC 3881, 6-year retention, tamper-evident WORM)
    - Session Security (automatic timeout, screen lock, secure cookies)
    - Privacy (PHI 18 direct identifiers, Data Minimization, Consent Directives, 42 CFR Part 2)
    """

    @classmethod
    async def analyze_requirement(cls, statement: str, evidence: str = "") -> Dict[str, Any]:
        """
        Extracts concrete security and privacy controls, identifying potential vulnerabilities.
        """
        system = (
            "You are a Senior Healthcare Cybersecurity & Privacy Officer. "
            "Analyze the given healthcare software requirement for necessary security and privacy controls. "
            "Never invent fictional laws or standards. Rely on HIPAA Security & Privacy Rules, NIST SP 800-66r2, and ISO 27799. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"security_controls\": [\"SEC-CTL-01: ...\", \"SEC-CTL-02: ...\"],\n"
            "  \"privacy_controls\": [\"PRIV-CTL-01: ...\", \"PRIV-CTL-02: ...\"],\n"
            "  \"break_glass_applicable\": true/false,\n"
            "  \"phi_sensitivity_level\": \"High\" | \"Medium\" | \"Low\" | \"None\",\n"
            "  \"vulnerabilities\": [\"Identified security gap or risk\"]\n"
            "}"
        )

        user_content = (
            f"Requirement: \"{statement}\"\n\n"
            f"=== RETRIEVED SECURITY & PRIVACY EVIDENCE ===\n{evidence[:1200]}\n\n"
            "Identify all mandatory security safeguards (MFA, RBAC, Break-Glass, Encryption, Audit Logs) "
            "and privacy protections (Consent, Data Minimization, PHI Masking) required."
        )

        fallback = {
            "security_controls": [
                "SEC-CTL-01: Role-Based Access Control (RBAC) enforcing treatment team relationship",
                "SEC-CTL-02: Emergency Break-Glass override with mandatory clinical justification and escalation audit",
                "SEC-CTL-03: Immutable audit logging capturing User ID, Patient MRN, Timestamp (UTC), and Action"
            ],
            "privacy_controls": [
                "PRIV-CTL-01: Minimum Necessary Standard limiting displayed data elements to current clinical encounter",
                "PRIV-CTL-02: Patient consent verification prior to external data disclosure"
            ],
            "break_glass_applicable": True,
            "phi_sensitivity_level": "High",
            "vulnerabilities": ["Potential unauthorized record inspection if treatment census filter is omitted"]
        }

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["security_controls", "privacy_controls"],
            fallback=fallback,
            max_tokens=320
        )

        return result
