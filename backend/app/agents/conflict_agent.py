import logging
from typing import List, Dict, Any
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class ConflictDetectionAgent:
    """
    Detects behavioral contradictions, duplications, and semantic inconsistencies
    between new requirements and existing baselined requirements.
    """

    @classmethod
    async def check_conflicts(
        cls,
        new_requirement: str,
        existing_requirements: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Cross-checks a candidate requirement against existing requirements.
        """
        if not existing_requirements:
            return {"has_conflict": False, "conflicts": []}

        existing_summaries = "\n".join(
            f"- [{r.get('id', 'REQ')}] {r.get('statement', '')}"
            for r in existing_requirements[:10]
        )

        system = (
            "You are a Healthcare Systems Consistency & Conflict Adjudicator. "
            "Examine whether the new requirement directly contradicts, duplicates, or creates "
            "an irreconcilable workflow with any existing requirement. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"has_conflict\": true/false,\n"
            "  \"conflicts\": [\n"
            "    {\n"
            "      \"conflicting_req_id\": \"REQ-XXX\",\n"
            "      \"conflict_type\": \"Direct Contradiction\" | \"Duplication\" | \"Timing Conflict\" | \"Permission Conflict\",\n"
            "      \"explanation\": \"Why these requirements conflict\",\n"
            "      \"suggested_resolution\": \"How to harmonize the conflict\"\n"
            "    }\n"
            "  ]\n"
            "}"
        )

        user_content = (
            f"NEW REQUIREMENT:\n\"{new_requirement}\"\n\n"
            f"EXISTING BASELINED REQUIREMENTS:\n{existing_summaries}\n\n"
            "Identify any conflicts or duplication."
        )

        fallback = {"has_conflict": False, "conflicts": []}

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["has_conflict"],
            fallback=fallback
        )

        return result
