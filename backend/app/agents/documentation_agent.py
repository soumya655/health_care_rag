import logging
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class DocumentationAgent:
    """
    Generates formal healthcare engineering artifacts:
    - Software Requirements Specification (SRS)
    - User Stories & Clinical Personas
    - Detailed Use Cases
    - Acceptance Criteria (Gherkin Syntax)
    - Requirements Traceability Matrix (RTM)
    - Risk Register
    Preserves end-to-end provenance: Stakeholder -> REQ -> Security Control -> Compliance -> Test -> SRS.
    """

    @classmethod
    async def generate_srs(
        cls,
        project_title: str,
        scope: str,
        requirements: List[Dict[str, Any]]
    ) -> str:
        """
        Generates a complete ISO/IEC/IEEE 29148 compliant SRS document.
        """
        req_text = "\n\n".join(
            f"### {r.get('id', 'REQ')}: {r.get('title', 'Requirement')}\n"
            f"- **Statement**: {r.get('statement', '')}\n"
            f"- **Category**: {r.get('category', 'Functional')} ({', '.join(r.get('categories', []))})\n"
            f"- **Priority**: {r.get('priority', 'Medium')} | **Confidence**: {r.get('confidence', 0.85)}\n"
            f"- **Clinical Justification**: {r.get('business_justification', 'Patient care and clinical safety')}\n"
            f"- **Security Controls**: {', '.join(r.get('security_controls', ['RBAC', 'Audit']))}\n"
            f"- **Regulatory Citations**: {', '.join(r.get('applicable_regulations', ['HIPAA § 164.312']))}\n"
            f"- **Acceptance Criteria**: {'; '.join(r.get('acceptance_criteria', ['System verifies conditions.']))}"
            for r in requirements[:15]
        )

        system = (
            "You are a Principal Healthcare Systems Engineer. "
            "Write a formal, comprehensive Software Requirements Specification (SRS) in markdown conforming to ISO 29148. "
            "Include Sections: 1. Introduction & Scope, 2. Overall Architecture & Safety Constraints, "
            "3. Specific System Features & Requirements, 4. Security & Privacy Controls (HIPAA/NIST), "
            "5. External Interfaces (HL7 FHIR R4), and 6. Verification & Traceability."
        )

        prompt = (
            f"Project: {project_title}\n"
            f"Clinical Scope: {scope}\n\n"
            f"=== BASELINED REQUIREMENTS ===\n{req_text}\n\n"
            "Produce the complete formal SRS document with complete technical depth."
        )

        return await llm_service.generate_text(prompt, system_prompt=system, temperature=0.2)

    @classmethod
    async def generate_user_stories(cls, requirements: List[Dict[str, Any]]) -> str:
        """Generates clinical user stories with Gherkin acceptance criteria."""
        req_summaries = "\n".join(
            f"- [{r.get('id')}] {r.get('statement')}" for r in requirements[:10]
        )
        system = "You are an Agile Healthcare Product Owner. Generate formal clinical user stories with Gherkin acceptance criteria."
        prompt = f"Requirements:\n{req_summaries}\n\nGenerate structured User Stories formatted as:\nStory ID, Persona, Goal, Clinical Outcome, Gherkin Scenarios."
        return await llm_service.generate_text(prompt, system_prompt=system, temperature=0.2)

    @classmethod
    async def generate_use_cases(cls, requirements: List[Dict[str, Any]]) -> str:
        """Generates detailed Cockburn-style clinical use cases."""
        req_summaries = "\n".join(
            f"- [{r.get('id')}] {r.get('statement')}" for r in requirements[:10]
        )
        system = "You are a Healthcare Systems Analyst. Generate detailed Cockburn-style clinical use cases (Actors, Preconditions, Trigger, Happy Path, Alternative Flows, Postconditions)."
        prompt = f"Requirements:\n{req_summaries}\n\nGenerate formal Use Case specifications."
        return await llm_service.generate_text(prompt, system_prompt=system, temperature=0.2)

    @classmethod
    async def generate_traceability_matrix(cls, requirements: List[Dict[str, Any]]) -> str:
        """Generates a markdown table linking Stakeholder -> REQ -> Security -> Compliance -> Test Case -> SRS."""
        lines = [
            "# Requirements Traceability Matrix (RTM)",
            "",
            "| Stakeholder ID | Requirement ID | Requirement Title | Category | Security Safeguard | Regulatory Mapping | Test Case ID | Status |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
        ]
        for i, r in enumerate(requirements, 1):
            stk_id = r.get("source_stakeholder", "Clinician")
            req_id = r.get("id", f"REQ-{i:03d}")
            title = r.get("title", "Clinical Feature")
            cat = r.get("category", "Functional")
            sec = r.get("security_controls", ["RBAC", "Audit Log"])[0] if r.get("security_controls") else "Standard RBAC"
            comp = r.get("applicable_regulations", ["HIPAA § 164.312"])[0] if r.get("applicable_regulations") else "HIPAA Security"
            tc_id = f"TC-{req_id.replace('REQ-', 'V&V-')}"
            status = r.get("approval_status", "Draft")
            lines.append(f"| {stk_id} | **{req_id}** | {title} | {cat} | {sec} | {comp} | `{tc_id}` | {status} |")

        return "\n".join(lines)

documentation_agent = DocumentationAgent()
