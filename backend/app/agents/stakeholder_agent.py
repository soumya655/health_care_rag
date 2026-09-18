import logging
from typing import Dict, Any, List, Optional
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class StakeholderInteractionAgent:
    """
    Adaptive requirements-gathering conversational agent.
    Dynamically generates follow-up probing questions across 26 healthcare dimensions.
    Detects vague, incomplete, or contradictory statements.
    """

    DIMENSIONS = [
        "business_objectives", "healthcare_workflow", "users_and_roles",
        "patient_journeys", "existing_systems", "inputs", "outputs",
        "clinical_rules", "exceptional_conditions", "data_collection",
        "data_retention", "authentication", "authorization", "privacy",
        "consent", "auditability", "security", "availability", "performance",
        "interoperability", "integration", "regulatory_constraints",
        "operational_constraints", "project_schedule", "budget",
        "testing_requirements", "failure_consequences"
    ]

    @classmethod
    async def process_turn(
        cls,
        conversation_history: List[Dict[str, str]],
        current_user_message: str,
        stakeholder_role: str = "Doctor",
        clinical_domain: str = "Clinical Workflow"
    ) -> Dict[str, Any]:
        """
        Evaluates the stakeholder's answer, identifies unexplored dimensions,
        checks for ambiguity, and formulates an adaptive response with targeted probing questions.
        """
        system = (
            "You are an expert Healthcare Clinical Requirements Analyst conducting an adaptive stakeholder interview. "
            "You are interviewing a clinical or administrative stakeholder. "
            "CRITICAL RULES:\n"
            "1. DO NOT use a rigid canned questionnaire. Adapt dynamically to the user's latest response.\n"
            "2. If the stakeholder provides a vague or incomplete answer (e.g., 'Doctors should access records'), "
            "do NOT assume missing details. Probe specifically on:\n"
            "   - Which specific doctor roles?\n"
            "   - Is access restricted to assigned patients?\n"
            "   - What happens in acute medical emergencies (Break-Glass)?\n"
            "   - Which specific patient data fields are visible?\n"
            "   - Audit logging and retention requirements?\n"
            "3. Identify unexplored healthcare dimensions.\n"
            "4. OUTPUT ONLY A JSON OBJECT with keys:\n"
            "   'agent_reply': string (your conversational, empathetic, and rigorous analyst response),\n"
            "   'detected_ambiguities': list of strings,\n"
            "   'targeted_follow_ups': list of 2-3 specific probing questions,\n"
            "   'dimensions_explored': list of strings matching covered dimensions,\n"
            "   'candidate_requirements': list of potential requirement statements identified so far."
        )

        history_formatted = "\n".join(
            f"{msg.get('role', 'user').upper()}: {msg.get('content', '')}"
            for msg in conversation_history[-6:]
        )

        user_content = (
            f"Stakeholder Role: {stakeholder_role}\n"
            f"Clinical Domain: {clinical_domain}\n\n"
            f"=== CONVERSATION RECENT TURNS ===\n{history_formatted}\n\n"
            f"LATEST STAKEHOLDER MESSAGE:\n\"{current_user_message}\"\n\n"
            "Analyze the message, identify any ambiguities, explore critical healthcare safety/privacy "
            "implications, and provide the next conversational turn."
        )

        fallback = {
            "agent_reply": (
                f"Thank you for that clinical perspective. To ensure patient safety and regulatory compliance, "
                f"I need to clarify a few specific operational details regarding {current_user_message[:60]}..."
            ),
            "detected_ambiguities": ["Missing explicit user role definitions", "Undefined emergency override policy"],
            "targeted_follow_ups": [
                "Should access be limited solely to patients with an active treatment relationship?",
                "What is the required workflow for emergency break-glass access?",
                "What specific patient data elements should be masked or restricted?"
            ],
            "dimensions_explored": ["authorization", "healthcare_workflow", "clinical_rules"],
            "candidate_requirements": [f"The system SHALL support {current_user_message}"]
        }

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["agent_reply", "targeted_follow_ups"],
            fallback=fallback
        )

        return result
