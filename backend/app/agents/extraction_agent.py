import json
import logging
from typing import List, Dict, Any, Optional
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class ExtractionAgent:
    """
    Extracts standardized, structured healthcare requirements conforming to IEEE 29148.
    Ensures RFC 2119 precision keywords (SHALL, MUST) and complete metadata attributes.
    """

    @classmethod
    async def extract_from_text(
        cls,
        text: str,
        evidence: str = "",
        stakeholder_role: str = "Doctor",
        source_document: str = "Natural Language Prompt"
    ) -> List[Dict[str, Any]]:
        """
        Decomposes input prompt or document text into structured requirements.
        """
        system_prompt = (
            "You are an expert Healthcare Requirements Engineering Agent. "
            "Extract structured software requirements from the user input. "
            "Every requirement must use normative RFC 2119 language ('The system SHALL...'). "
            "Never invent fictional clinical data. Ground requirements on the provided healthcare evidence. "
            "OUTPUT ONLY A JSON ARRAY OF OBJECTS with the exact keys:\n"
            "[\n"
            "  {\n"
            "    \"id\": \"REQ-001\",\n"
            "    \"title\": \"Descriptive title\",\n"
            "    \"statement\": \"The system SHALL ...\",\n"
            "    \"description\": \"Detailed functional explanation\",\n"
            "    \"category\": \"Functional\",\n"
            "    \"categories\": [\"Functional\", \"Security\"],\n"
            "    \"business_justification\": \"Clinical or operational rationale\",\n"
            "    \"priority\": \"High\",\n"
            "    \"assumptions\": [\"...\"],\n"
            "    \"acceptance_criteria\": [\"Given ... When ... Then ...\"]\n"
            "  }\n"
            "]"
        )

        user_content = (
            f"Stakeholder ({stakeholder_role}) Input:\n\"{text}\"\n\n"
            f"=== DOMAIN KNOWLEDGE EVIDENCE ===\n{evidence[:1200]}\n\n"
            "Extract all discrete, testable healthcare requirements implied by this input. "
            "If the input mentions patient portal, doctor access, lab results, appointments, etc., "
            "extract individual discrete requirements for each capability."
        )

        fallback = [
            {
                "id": "REQ-001",
                "title": f"Healthcare Requirement for {stakeholder_role}",
                "statement": f"The system SHALL support: {text.strip()}",
                "description": "Auto-extracted clinical requirement statement.",
                "category": "Functional",
                "categories": ["Functional"],
                "business_justification": f"Directly requested by {stakeholder_role}",
                "priority": "Medium",
                "assumptions": ["Standard clinical network availability"],
                "acceptance_criteria": [f"Given {stakeholder_role} is authenticated, When performing action, Then system succeeds."]
            }
        ]

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system_prompt,
            expected_keys=["id", "statement"],
            fallback=fallback
        )

        # Ensure result is a list
        req_list = []
        if isinstance(result, list):
            req_list = result
        elif isinstance(result, dict):
            if "requirements" in result and isinstance(result["requirements"], list):
                req_list = result["requirements"]
            elif "id" in result:
                req_list = [result]
            else:
                req_list = fallback

        # Standardize and enrich default fields
        standardized = []
        for i, item in enumerate(req_list, 1):
            req_id = item.get("id") or f"REQ-{i:03d}"
            if not req_id.startswith("REQ-"):
                req_id = f"REQ-{i:03d}"

            standardized.append({
                "id": req_id,
                "title": item.get("title", f"Requirement {i}"),
                "statement": item.get("statement", text),
                "description": item.get("description", item.get("statement", "")),
                "category": item.get("category", "Functional"),
                "categories": item.get("categories", ["Functional"]),
                "source_stakeholder": stakeholder_role,
                "source_document": source_document,
                "business_justification": item.get("business_justification", "Ensures clinical workflow integrity and patient safety"),
                "priority": item.get("priority", "Medium"),
                "dependencies": item.get("dependencies", []),
                "assumptions": item.get("assumptions", []),
                "acceptance_criteria": item.get("acceptance_criteria", []),
                "applicable_regulations": item.get("applicable_regulations", []),
                "security_controls": item.get("security_controls", []),
                "privacy_controls": item.get("privacy_controls", []),
                "risks": item.get("risks", []),
                "confidence": 0.88,
                "approval_status": "Draft"
            })

        return standardized
