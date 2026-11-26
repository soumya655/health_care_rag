import logging
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class DocumentationAgent:
    """
    Generates formal healthcare engineering artifacts:
    - Software Requirements Specification (SRS) conforming to IEEE 830 / ISO/IEC/IEEE 29148
    - User Stories & Clinical Personas
    - Detailed Use Cases
    - Acceptance Criteria (Gherkin Syntax)
    - Requirements Traceability Matrix (RTM)
    Preserves end-to-end provenance: Source Statement -> REQ -> Evidence -> Verification -> SRS.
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
            for r in requirements[:25]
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
            f"- [{r.get('id')}] {r.get('statement')}" for r in requirements[:15]
        )
        system = "You are an Agile Healthcare Product Owner. Generate formal clinical user stories with Gherkin acceptance criteria."
        prompt = f"Requirements:\n{req_summaries}\n\nGenerate structured User Stories formatted as:\nStory ID, Persona, Goal, Clinical Outcome, Gherkin Scenarios."
        return await llm_service.generate_text(prompt, system_prompt=system, temperature=0.2)

    @classmethod
    async def generate_use_cases(cls, requirements: List[Dict[str, Any]]) -> str:
        """Generates detailed Cockburn-style clinical use cases."""
        req_summaries = "\n".join(
            f"- [{r.get('id')}] {r.get('statement')}" for r in requirements[:15]
        )
        system = "You are a Healthcare Systems Analyst. Generate detailed Cockburn-style clinical use cases (Actors, Preconditions, Trigger, Happy Path, Alternative Flows, Postconditions)."
        prompt = f"Requirements:\n{req_summaries}\n\nGenerate formal Use Case specifications."
        return await llm_service.generate_text(prompt, system_prompt=system, temperature=0.2)

    @classmethod
    def _build_traceability_matrix(cls, requirements: List[Dict[str, Any]]) -> str:
        """Generates a markdown table linking Source Statement -> REQ -> Category -> Verification -> Evidence -> Status."""
        lines = [
            "# Requirements Traceability Matrix (RTM)",
            "",
            "| Req ID | Category | Title | Source Statement | Verification | Supporting Evidence / Standard | Status |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
        ]
        for i, r in enumerate(requirements, 1):
            req_id = r.get("id", f"REQ-{i:03d}")
            cat = r.get("category", "Functional")
            title = str(r.get("title", "Feature")).replace("|", "/")
            src = str(r.get("source_statement") or r.get("source_stakeholder") or "Use Case").replace("|", "/")
            if len(src) > 95:
                src = src[:92] + "..."
            verif = f"{r.get('verification_method', 'Test')} (`TC-{req_id}`)"
            ev_list = r.get("supporting_evidence") or []
            if ev_list and isinstance(ev_list[0], dict):
                ev_str = f"{ev_list[0].get('title', 'Standard')} ({ev_list[0].get('source', '')})"
            elif r.get("applicable_regulations"):
                ev_str = str(r["applicable_regulations"][0])
            else:
                ev_str = "Use Case Direct"
            ev_str = ev_str.replace("|", "/")
            status = r.get("verification_status") or r.get("approval_status", "Verified")
            lines.append(f"| **{req_id}** | {cat} | {title} | {src} | {verif} | {ev_str} | {status} |")

        return "\n".join(lines)

    @classmethod
    async def generate_traceability_matrix(cls, requirements: List[Dict[str, Any]]) -> str:
        """Async wrapper preserving /artifacts/traceability compatibility."""
        return cls._build_traceability_matrix(requirements)

    @classmethod
    async def generate_ieee_srs(
        cls,
        project_title: str,
        use_case: str,
        stakeholder_role: str,
        requirements: List[Dict[str, Any]],
        citations: List[Dict[str, Any]] = None,
        risks: List[Dict[str, Any]] = None,
    ) -> str:
        """
        Generates a complete IEEE Std 830 / ISO/IEC/IEEE 29148 Software Requirements
        Specification (SRS) document strictly from human-verified requirements,
        categorized into FR (Section 3), External Interfaces IR (Section 4),
        and NFR/SEC/PR/CR (Section 5), with Appendix B Traceability Matrix.
        """
        import datetime
        citations = citations or []
        risks = risks or []
        today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

        def format_req_block(r: Dict[str, Any], sec_num: str) -> str:
            req_id = r.get("id", "REQ")
            acs = r.get("acceptance_criteria") or ["Given an authorized user, When executed, Then verified outcome occurs."]
            ac_md = "\n  - ".join(acs)
            ev_list = r.get("supporting_evidence") or []
            ev_md = "; ".join(f"{e.get('title', '')} ({e.get('source', '')})" for e in ev_list[:2]) or "Direct from use case"
            clar_notes = r.get("ambiguity_notes") or []
            clar_md = f"\n- **Clarification / Open Policy Notes**: {'; '.join(clar_notes)}" if clar_notes else ""
            return (
                f"#### {sec_num} {req_id}: {r.get('title', 'Requirement')}\n"
                f"- **Statement**: {r.get('statement', '')}\n"
                f"- **Priority**: {r.get('priority', 'High')} | **Actor**: {r.get('source_stakeholder', stakeholder_role)} | **Verification**: {r.get('verification_method', 'Test')}\n"
                f"- **Originating Source**: {r.get('source_statement', 'Use Case Input')}\n"
                f"- **RAG Evidence ({r.get('support_type', 'Grounded')})**: {ev_md}{clar_md}\n"
                f"- **Acceptance Criteria**:\n  - {ac_md}"
            )

        fr_reqs = [r for r in requirements if r.get("category") == "Functional"]
        ir_reqs = [r for r in requirements if r.get("category") == "Interface & Interoperability"]
        sec_reqs = [r for r in requirements if r.get("category") == "Security"]
        pr_reqs = [r for r in requirements if r.get("category") == "Privacy"]
        nfr_reqs = [r for r in requirements if r.get("category") == "Non-Functional"]
        cr_reqs = [r for r in requirements if r.get("category") == "Regulatory & Compliance"]

        fr_block = "\n\n".join(format_req_block(r, f"3.{i}") for i, r in enumerate(fr_reqs, 1)) or "_No functional requirements verified._"
        ir_block = "\n\n".join(format_req_block(r, f"4.3.{i}") for i, r in enumerate(ir_reqs, 1)) or "- Standard RESTful web and clinical API interfaces per verified requirements."
        sec_block = "\n\n".join(format_req_block(r, f"5.2.{i}") for i, r in enumerate(sec_reqs, 1)) or "_No dedicated security requirements specified._"
        pr_block = "\n\n".join(format_req_block(r, f"5.3.{i}") for i, r in enumerate(pr_reqs, 1)) or "_No dedicated privacy requirements specified._"
        nfr_block = "\n\n".join(format_req_block(r, f"5.1.{i}") for i, r in enumerate(nfr_reqs, 1)) or "_No dedicated non-functional requirements specified._"
        cr_block = "\n\n".join(format_req_block(r, f"5.4.{i}") for i, r in enumerate(cr_reqs, 1)) or "_No dedicated compliance requirements specified._"

        cit_lines = "\n".join(
            f"- **[REF-{i}]** {c.get('title', 'Standard')} — *{c.get('source', 'Reference')}* (Category: {c.get('category', 'General')}, Jurisdiction: {c.get('jurisdiction', 'General')})"
            for i, c in enumerate(citations[:10], 1)
        ) or "- **[REF-1]** ISO/IEC/IEEE 29148:2018 Systems and Software Engineering — Requirements Engineering"

        actors_found = sorted({r.get("source_stakeholder", stakeholder_role) for r in requirements})
        req_brief = "\n".join(f"- [{r.get('id')}] ({r.get('category')}) {r.get('statement')}" for r in requirements[:20])

        system = (
            "You are a Principal Systems Engineer writing Sections 1 and 2 of an IEEE Std 830 / ISO 29148 SRS.\n"
            "Base your summary strictly on the verified requirements provided. Do NOT invent unverified features or numeric limits.\n"
            "OUTPUT ONLY VALID JSON with keys:\n"
            "{\n"
            "  \"purpose\": \"Concise 1.1 Purpose paragraph\",\n"
            "  \"product_scope\": \"Concise 1.4 Product Scope paragraph\",\n"
            "  \"product_perspective\": \"2.1 System context and integration perspective\",\n"
            "  \"operating_environment\": \"2.4 Operating environment\",\n"
            "  \"design_constraints\": \"2.5 Design and regulatory constraints\",\n"
            "  \"assumptions_dependencies\": \"2.6 Assumptions and open policy dependencies\"\n"
            "}"
        )
        prompt = (
            f"Project: {project_title}\n"
            f"Actors: {', '.join(actors_found)}\n"
            f"Verified Requirements ({len(requirements)}):\n{req_brief}\n"
        )

        fallback_sections = {
            "purpose": f"This Software Requirements Specification (SRS) establishes the verified baseline for **{project_title}**, comprising {len(requirements)} human-verified atomic requirements across functional, security, privacy, non-functional, interface, and compliance categories.",
            "product_scope": f"The system supports the verified operational workflows for {', '.join(actors_found)} while enforcing role-based access control, auditability, privacy consent, and system resilience.",
            "product_perspective": "The platform operates as a modular, role-governed web application backed by relational persistence, encrypted storage, and immutable audit logging.",
            "operating_environment": "Modern web browser clients communicating over encrypted transport with containerized or on-premises application and database services.",
            "design_constraints": "Must adhere to RFC 2119 normative requirements, applicable statutory healthcare data protection rules cited in Section 1.5, and explicit stakeholder-configured security policies.",
            "assumptions_dependencies": "Configurable policy parameters (such as exact session inactivity timeouts, backup schedules, and encryption cipher suites) are to be confirmed by Security & Operations stakeholders prior to production deployment."
        }

        sections = await llm_service.generate_json(
            prompt=prompt,
            system_prompt=system,
            expected_keys=["purpose", "product_scope"],
            fallback=fallback_sections,
            max_tokens=420,
            retries=1,
        )
        if not isinstance(sections, dict):
            sections = fallback_sections

        def sec(key: str) -> str:
            val = sections.get(key)
            if isinstance(val, list):
                return "\n".join(f"- {x}" for x in val)
            return str(val or fallback_sections[key])

        product_functions_md = "\n".join(f"- **{r['id']}**: {r['title']}" for r in requirements)
        user_classes_md = "\n".join(
            f"- **{act}**: Executes verified capabilities assigned to the {act} role."
            for act in actors_found
        )

        rtm_md = cls._build_traceability_matrix(requirements)

        risk_lines = [
            "| Risk ID | Category | Hazard / Risk Description | L | I | Severity | Mitigation Strategy | Owner |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |"
        ]
        if risks:
            for i, rk in enumerate(risks, 1):
                risk_lines.append(
                    f"| {rk.get('risk_id', f'RSK-{i:03d}')} | {rk.get('category', 'Operational')} | "
                    f"{str(rk.get('description', '')).replace('|', '/')} | {rk.get('likelihood', 3)} | {rk.get('impact', 3)} | "
                    f"**{rk.get('severity', 9)}** | {str(rk.get('mitigation', '')).replace('|', '/')} | {rk.get('owner', 'System Owner')} |"
                )
        else:
            risk_lines.append("| RSK-001 | Security | Unauthorized record access or unlogged emergency override | 2 | 4 | **8** | Enforce RBAC, MFA, and immutable break-glass audit logging | Security Officer |")
        risk_table = "\n".join(risk_lines)

        ieee_srs = f"""# IEEE Software Requirements Specification (SRS)
## {project_title}

**Standard**: IEEE Std 830 / ISO/IEC/IEEE 29148:2018  
**Version**: 1.0 (Human-Verified Baseline)  
**Date**: {today_str}  
**Primary Stakeholder**: {stakeholder_role}  
**Verified Baseline Composition**: {len(fr_reqs)} Functional (FR) · {len(sec_reqs)} Security (SEC) · {len(pr_reqs)} Privacy (PR) · {len(nfr_reqs)} Non-Functional (NFR) · {len(ir_reqs)} Interface (IR) · {len(cr_reqs)} Compliance (CR)

---

## 1. Introduction

### 1.1 Purpose
{sec("purpose")}

### 1.2 Document Conventions
This specification uses **RFC 2119** normative terminology:
- **SHALL**: Mandatory verified requirement.
- **SHOULD**: Recommended capability when explicitly justified.
- **MAY**: Optional capability.

### 1.3 Intended Audience and Reading Suggestions
- **Clinical & Business Stakeholders**: Review Sections 1, 2, and 3.
- **Software Architects & Developers**: Review Sections 2, 3, 4, and 5.
- **Security, Privacy & Compliance Officers**: Review Sections 1.5, 5.2, 5.3, 5.4, and Appendix C.
- **QA & Verification Engineers**: Review Section 3/5 Acceptance Criteria and Appendix B (RTM).

### 1.4 Product Scope
{sec("product_scope")}

### 1.5 References (RAG-Grounded Standards & Evidence)
{cit_lines}

---

## 2. Overall Description

### 2.1 Product Perspective
{sec("product_perspective")}

### 2.2 Product Functions
{product_functions_md}

### 2.3 User Classes and Characteristics
{user_classes_md}

### 2.4 Operating Environment
{sec("operating_environment")}

### 2.5 Design and Implementation Constraints
{sec("design_constraints")}

### 2.6 Assumptions and Dependencies
{sec("assumptions_dependencies")}

---

## 3. Specific System Features and Functional Requirements

{fr_block}

---

## 4. External Interface Requirements

### 4.1 User Interfaces
- Role-tailored web portal and clinical/administrative views matching verified actor permissions.

### 4.2 Hardware Interfaces
- Standard clinical workstations, secure terminals, and consumer browsers for patient portal access.

### 4.3 Software & Interoperability Interfaces
{ir_block}

### 4.4 Communications Interfaces
- Encrypted HTTPS/TLS transport for all authenticated web and API sessions.

---

## 5. Other Nonfunctional Requirements

### 5.1 Performance, Reliability & Availability Requirements (NFR)
{nfr_block}

### 5.2 Security Requirements (SEC)
{sec_block}

### 5.3 Privacy Requirements (PR)
{pr_block}

### 5.4 Regulatory & Compliance Requirements (CR)
{cr_block}

---

## 6. Appendices

### Appendix A: Glossary
- **RBAC**: Role-Based Access Control restricting resources by user role.
- **Break-Glass**: Audited emergency access override requiring documented justification.
- **RAG**: Retrieval-Augmented Generation grounded in the curated local knowledge base.
- **RTM**: Requirements Traceability Matrix linking originating use case statements to tests and evidence.

### Appendix B: {rtm_md.lstrip('# ').strip()}

### Appendix C: Risk & Hazard Summary
{risk_table}
"""
        return ieee_srs.strip()


documentation_agent = DocumentationAgent()
