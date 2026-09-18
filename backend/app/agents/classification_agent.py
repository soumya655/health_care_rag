import logging
from typing import List, Dict, Any
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class ClassificationAgent:
    """
    Multi-label requirements classification across 13 standardized healthcare categories:
    Business, Stakeholder, Functional, Security, Privacy, Regulatory/Compliance,
    Performance, Availability/Reliability, Usability, Data Management, Integration,
    Audit/Reporting, Operational/Maintenance.
    """

    CATEGORIES = [
        "Business",
        "Stakeholder",
        "Functional",
        "Security",
        "Privacy",
        "Regulatory/Compliance",
        "Performance",
        "Availability/Reliability",
        "Usability",
        "Data Management",
        "Integration",
        "Audit/Reporting",
        "Operational/Maintenance"
    ]

    KEYWORD_HEURISTICS = {
        "Security": ["authenticat", "mfa", "password", "encrypt", "rbac", "access control", "break-glass", "session", "tls", "token"],
        "Privacy": ["phi", "patient data", "consent", "confidential", "de-identify", "minimization", "retention", "anonym"],
        "Regulatory/Compliance": ["hipaa", "fda", "samd", "hitech", "cures act", "statute", "regulation", "legal", "mandate"],
        "Functional": ["shall allow", "shall display", "shall calculate", "shall book", "shall record", "order", "portal", "schedule"],
        "Performance": ["latency", "millisecond", "response time", "concurrency", "throughput", "scale"],
        "Availability/Reliability": ["uptime", "failover", "disaster recovery", "backup", "five nines", "resilience"],
        "Integration": ["fhir", "hl7", "api", "interface", "interoperab", "dicom", "restful", "mllp"],
        "Audit/Reporting": ["audit", "log", "trace", "forensic", "atna", "report"],
        "Data Management": ["database", "schema", "store", "purge", "archive", "export", "migration"]
    }

    @classmethod
    async def classify_requirement(cls, statement: str) -> List[str]:
        """
        Performs multi-label classification using combined deterministic rules and local Qwen analysis.
        """
        statement_lower = statement.lower()
        matched = set()

        # Deterministic keyword heuristics
        for cat, kws in cls.KEYWORD_HEURISTICS.items():
            if any(kw in statement_lower for kw in kws):
                matched.add(cat)

        # Fallback/enhancement with local Qwen
        if len(matched) < 2:
            system = (
                "You are a healthcare requirements classification expert. "
                "Classify the requirement into one or more categories from: "
                f"{cls.CATEGORIES}. "
                "Output ONLY a JSON object with key 'categories' containing an array of strings."
            )
            prompt = f"Requirement statement: '{statement}'"
            res = await llm_service.generate_json(
                prompt=prompt,
                system_prompt=system,
                expected_keys=["categories"],
                fallback={"categories": list(matched) if matched else ["Functional"]}
            )
            llm_cats = res.get("categories", [])
            for c in llm_cats:
                if c in cls.CATEGORIES:
                    matched.add(c)

        if not matched:
            matched.add("Functional")

        return list(matched)
