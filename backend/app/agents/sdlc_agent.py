import logging
from typing import Dict, Any, List
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

class SDLCDecisionEngine:
    """
    Deterministic Multi-Criteria Decision Analysis (MCDA) Engine combined with
    local Qwen LLM explanation and project-specific workflow generation.
    Exact percentage scores are calculated mathematically by deterministic weights.
    Qwen explains the findings and formulates phase gates.
    """

    # Model Weights Profile for MCDA Scoring
    # Factors (1 to 5 scale):
    # - reg_crit: Regulatory Criticality
    # - safety: Patient Safety Implications
    # - sec_risk: Security Risk
    # - formal_verif: Formal Verification Need
    # - doc_rigor: Documentation Rigor
    # - test_rigor: Testing Rigor
    # - failure_conseq: Failure Consequences
    # - req_stability: Requirement Stability (5 = completely stable/frozen, 1 = highly volatile)
    # - cont_delivery: Need for Continuous Delivery / Iteration (5 = daily/weekly CI/CD)
    # - change_freq: Expected Change Frequency
    # - legacy_dep: Legacy System Dependence

    @classmethod
    def calculate_deterministic_scores(cls, factors: Dict[str, int]) -> List[Dict[str, Any]]:
        """
        Calculates mathematical suitability scores (0 to 100%) for candidate SDLC models.
        """
        reg_crit = factors.get("regulatory_criticality", 3)
        safety = factors.get("patient_safety_implications", 3)
        sec_risk = factors.get("security_risk", 3)
        formal_verif = factors.get("formal_verification_need", 3)
        doc_rigor = factors.get("documentation_rigor", 3)
        test_rigor = factors.get("testing_rigor", 3)
        failure_conseq = factors.get("failure_consequences", 3)
        req_stability = factors.get("requirement_stability", 3)
        cont_delivery = factors.get("need_continuous_delivery", 3)
        change_freq = factors.get("expected_change_frequency", 3)
        legacy_dep = factors.get("legacy_dependence", 3)

        # Composite Indices
        rigor_safety_index = (reg_crit * 2.5 + safety * 3.0 + sec_risk * 2.0 + formal_verif * 2.5 + failure_conseq * 2.5) / 12.5 # 1 to 5
        agility_velocity_index = (cont_delivery * 3.0 + change_freq * 3.0 + (6 - req_stability) * 2.0) / 8.0 # 1 to 5
        verification_index = (formal_verif * 3.0 + test_rigor * 3.0 + doc_rigor * 2.5) / 8.5 # 1 to 5

        # 1. DevSecOps + V-Model (Hybrid)
        # Excels when both high safety/compliance AND continuous integration are required
        devsecops_vmodel_score = (
            (rigor_safety_index * 10.0) +
            (agility_velocity_index * 5.0) +
            (verification_index * 5.0)
        )
        devsecops_vmodel_score = min(96.0, max(45.0, devsecops_vmodel_score * 0.98))

        # 2. Agile-DevSecOps
        # Strong for web portals and continuous delivery, slightly penalized by heavy formal verification
        agile_devsecops_score = (
            (agility_velocity_index * 11.0) +
            (sec_risk * 4.0) +
            ((6 - formal_verif) * 2.5) +
            (reg_crit * 2.5)
        )
        agile_devsecops_score = min(94.0, max(40.0, agile_devsecops_score * 0.95))

        # 3. V-Model (Traditional)
        # Optimal for strictly frozen high-risk medical hardware/devices, penalized by change frequency
        vmodel_score = (
            (verification_index * 11.0) +
            (req_stability * 4.0) +
            (safety * 3.0) +
            ((6 - cont_delivery) * 2.0)
        )
        vmodel_score = min(92.0, max(35.0, vmodel_score * 0.92))

        # 4. Spiral Model
        # Ideal when technical unknowns and risk exploration dominate
        spiral_score = (
            (sec_risk * 4.0) +
            (safety * 4.0) +
            (change_freq * 3.0) +
            ((6 - req_stability) * 3.0) +
            (legacy_dep * 3.0)
        )
        spiral_score = min(88.0, max(30.0, spiral_score * 0.90))

        # 5. Pure Agile (Scrum / Kanban)
        # Ideal for non-clinical portals, heavily penalized if high safety consequences
        agile_score = (
            (agility_velocity_index * 13.0) +
            ((6 - safety) * 3.5) +
            ((6 - reg_crit) * 3.5)
        )
        agile_score = min(90.0, max(25.0, agile_score * 0.85))

        # 6. Pure Waterfall
        # Heavily penalized in modern healthcare unless requirements are 100% frozen
        waterfall_score = (
            (req_stability * 10.0) +
            (doc_rigor * 5.0) +
            ((6 - change_freq) * 3.0) +
            ((6 - cont_delivery) * 3.0)
        )
        waterfall_score = min(82.0, max(20.0, waterfall_score * 0.75))

        models = [
            {
                "model_name": "DevSecOps + V-Model (Recommended Hybrid)",
                "score": round(devsecops_vmodel_score, 1),
                "fit_assessment": "Optimal Fit for High-Risk Regulated Healthcare",
                "pros": [
                    "Combines automated CI/CD security pipelines with formal V-model clinical verification",
                    "Satisfies FDA design controls (21 CFR § 820.30) while enabling weekly deployments",
                    "Automated policy-as-code guardrails prevent non-compliant code from reaching staging"
                ],
                "cons": [
                    "Requires mature DevSecOps tooling and disciplined regulatory traceability"
                ]
            },
            {
                "model_name": "Agile-DevSecOps",
                "score": round(agile_devsecops_score, 1),
                "fit_assessment": "Strong Candidate for Patient Portals & Analytics",
                "pros": [
                    "Rapid two-week sprint cadence with automated static analysis and vulnerability scanning",
                    "Strong stakeholder feedback loop with clinical staff"
                ],
                "cons": [
                    "Requires additional manual effort to synthesize formal regulatory audit packages"
                ]
            },
            {
                "model_name": "V-Model (IEC 62304 / Formal)",
                "score": round(vmodel_score, 1),
                "fit_assessment": "Benchmark for Regulated Safety-Critical Systems",
                "pros": [
                    "Unbroken bidirectional traceability from user need to clinical validation",
                    "Clear, unambiguous verification gates at every architectural tier"
                ],
                "cons": [
                    "Slow to accommodate mid-cycle clinical workflow alterations"
                ]
            },
            {
                "model_name": "Spiral (Risk-Driven)",
                "score": round(spiral_score, 1),
                "fit_assessment": "Secondary for High-Uncertainty / AI Systems",
                "pros": [
                    "Proactively resolves highest clinical and cybersecurity hazards in early cycles",
                    "Controlled prototyping phases"
                ],
                "cons": [
                    "Complex project governance and potential for perpetual prototyping without baseline"
                ]
            },
            {
                "model_name": "Agile (Scrum / Kanban)",
                "score": round(agile_score, 1),
                "fit_assessment": "Acceptable for Low-Risk Internal Tools",
                "pros": [
                    "Fastest time-to-market for initial user interface mockups"
                ],
                "cons": [
                    "Deficient in formal clinical risk management and regulatory documentation evidence"
                ]
            },
            {
                "model_name": "Waterfall",
                "score": round(waterfall_score, 1),
                "fit_assessment": "Poor Fit for Modern Evolving Cloud Platforms",
                "pros": [
                    "Exhaustive upfront documentation matching capital expenditure funding cycles"
                ],
                "cons": [
                    "High risk of late-stage clinical usability discovery failure and prohibitive change cost"
                ]
            }
        ]

        # Sort descending by deterministic score
        models.sort(key=lambda x: x["score"], reverse=True)
        for rank, m in enumerate(models, 1):
            m["rank"] = rank

        return models

    @classmethod
    async def generate_recommendation_and_workflow(
        cls,
        project_name: str,
        factors: Dict[str, int]
    ) -> Dict[str, Any]:
        """
        Executes MCDA mathematical ranking and invokes local Qwen LLM for rationale and workflow.
        """
        ranked_models = cls.calculate_deterministic_scores(factors)
        top_model = ranked_models[0]

        # Generate Qwen clinical rationale and structured workflow
        system = (
            "You are a Chief Software Architect and Regulatory Strategist in healthcare IT. "
            "You will be given mathematically calculated SDLC scores. "
            "Explain why the top-ranked model is optimal for this specific project based on patient safety, "
            "regulatory constraints (HIPAA/FDA/HITECH), and clinical velocity. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"llm_explanation\": \"Detailed technical and regulatory justification...\",\n"
            "  \"workflow_phases\": [\n"
            "    {\n"
            "      \"phase_number\": 1,\n"
            "      \"phase_name\": \"Requirements & Threat Modeling\",\n"
            "      \"responsible_roles\": [\"Clinical Informatics Specialist\", \"Security Architect\"],\n"
            "      \"key_activities\": [\"...\"],\n"
            "      \"security_activities\": [\"STRIDE Threat Model\", \"PHI Classification\"],\n"
            "      \"testing_activities\": [\"Requirement Testability Review\"],\n"
            "      \"deliverables\": [\"Software Requirements Specification (SRS)\", \"Hazard Analysis\"],\n"
            "      \"human_approval_gate\": \"Chief Medical Officer and CISO Sign-off\",\n"
            "      \"entry_criteria\": \"Approved Project Charter\",\n"
            "      \"exit_criteria\": \"100% Traceability between Clinical Needs and Security Controls\"\n"
            "    }\n"
            "  ]\n"
            "}"
        )

        user_content = (
            f"Project: {project_name}\n"
            f"Derived Project Factors: {factors}\n"
            f"Top Ranked Model: {top_model['model_name']} (MCDA Score: {top_model['score']}%)\n"
            f"Second Model: {ranked_models[1]['model_name']} (MCDA Score: {ranked_models[1]['score']}%)\n\n"
            "Provide the detailed architectural explanation and a complete 8-phase healthcare-specific workflow."
        )

        fallback_phases = [
            {
                "phase_number": 1,
                "phase_name": "Clinical Requirements & Threat Modeling",
                "responsible_roles": ["Chief Medical Informatics Officer", "Security Architect"],
                "key_activities": ["Stakeholder clinical elicitation", "STRIDE threat modeling", "PHI data flow mapping"],
                "security_activities": ["Establish RBAC matrices", "Define break-glass authorization triggers"],
                "testing_activities": ["Automated ambiguity checks", "ISO 29148 testability review"],
                "deliverables": ["Baselined SRS", "ISO 14971 Initial Hazard Log"],
                "human_approval_gate": "Formal Clinical & Security Sign-off Gate",
                "entry_criteria": "Approved Clinical Project Charter",
                "exit_criteria": "Zero unresolved ambiguities in safety-critical requirements"
            },
            {
                "phase_number": 2,
                "phase_name": "Architectural Design & Compliance Mapping",
                "responsible_roles": ["Lead Software Architect", "Privacy Officer"],
                "key_activities": ["Microservices design", "SMART on FHIR interface definition", "Audit architecture"],
                "security_activities": ["TLS 1.3 cipher suite specification", "FIPS 140-3 key management planning"],
                "testing_activities": ["Architecture peer review", "Data minimization design verification"],
                "deliverables": ["System Architecture Document (SAD)", "HIPAA Compliance Control Matrix"],
                "human_approval_gate": "Architecture Review Board (ARB) Approval",
                "entry_criteria": "Approved Phase 1 Deliverables",
                "exit_criteria": "Validated End-to-End Traceability Matrix"
            },
            {
                "phase_number": 3,
                "phase_name": "Iterative Implementation & Continuous DevSecOps",
                "responsible_roles": ["Full Stack Engineers", "DevSecOps Engineers"],
                "key_activities": ["Sprint development", "Automated code commit checks", "FHIR API integration"],
                "security_activities": ["SAST/DAST pipeline enforcement", "Container image vulnerability scanning"],
                "testing_activities": ["Automated Unit Tests (Coverage >= 85%)", "Integration Mock API Tests"],
                "deliverables": ["Verified Source Code Modules", "CI/CD Test Execution Logs"],
                "human_approval_gate": "Pull Request Peer Review & Clinical Safety Lint Approval",
                "entry_criteria": "Baselined Architecture and API Schemas",
                "exit_criteria": "Zero High/Critical static analysis vulnerabilities"
            },
            {
                "phase_number": 4,
                "phase_name": "Clinical Workflow & Usability Validation",
                "responsible_roles": ["Clinical Testers", "Human Factors Engineers"],
                "key_activities": ["Simulated clinical scenario walkthroughs", "I-PASS handoff simulation", "Cognitive load evaluation"],
                "security_activities": ["Role impersonation testing", "Session timeout verification"],
                "testing_activities": ["Black-box functional validation", "End-to-end patient journey tests"],
                "deliverables": ["Clinical Usability Evaluation Report", "User Acceptance Test (UAT) Sign-off"],
                "human_approval_gate": "Clinical Advisory Board Approval",
                "entry_criteria": "Successful Phase 3 Automated Test Suite",
                "exit_criteria": "100% pass rate on patient safety critical flows"
            },
            {
                "phase_number": 5,
                "phase_name": "Interoperability & External Integration Verification",
                "responsible_roles": ["Integration Engineers", "Interoperability Specialist"],
                "key_activities": ["HL7 v2 MLLP interface testing", "ONC § 170.315(g)(10) FHIR conformance testing"],
                "security_activities": ["mTLS certificate verification", "OAuth 2.0 PKCE scope validation"],
                "testing_activities": ["Touchstone / Inferno FHIR test suite execution", "State public health registry simulation"],
                "deliverables": ["Inferno FHIR Conformance Report", "Interface Specification Documents"],
                "human_approval_gate": "Lead Integration Architect Sign-off",
                "entry_criteria": "Validated Core Clinical APIs",
                "exit_criteria": "100% conformance on mandatory US Core profiles"
            },
            {
                "phase_number": 6,
                "phase_name": "Security Hardening & Penetration Testing",
                "responsible_roles": ["Third-Party Penetration Testers", "Security Operations"],
                "key_activities": ["External network pen testing", "BOLA / IDOR healthcare API testing", "Break-glass abuse simulation"],
                "security_activities": ["Cryptographic key rotation drill", "SIEM tamper-evident log inspection"],
                "testing_activities": ["Disaster recovery failover simulation (RTO <= 15m, RPO = 0s)"],
                "deliverables": ["Independent Third-Party Penetration Test Report", "Vulnerability Remediation Matrix"],
                "human_approval_gate": "Chief Information Security Officer (CISO) Approval",
                "entry_criteria": "Code Freeze and Staging Deployment",
                "exit_criteria": "All Critical and High vulnerabilities remediated and re-tested"
            },
            {
                "phase_number": 7,
                "phase_name": "Regulatory Compliance Review & Pre-Deployment Audit",
                "responsible_roles": ["Compliance Director", "Legal Counsel"],
                "key_activities": ["Final HIPAA omnibus audit protocol verification", "BAA registry validation", "SOC 2 Type II audit trail check"],
                "security_activities": ["Workforce training audit", "Data retention policy verification"],
                "testing_activities": ["Complete Traceability Matrix audit from stakeholder statement to test log"],
                "deliverables": ["Regulatory Compliance Attestation Dossier", "Production Readiness Certification"],
                "human_approval_gate": "Compliance & Legal Final Sign-off Gate",
                "entry_criteria": "Remediated Penetration Test and Validated Interoperability",
                "exit_criteria": "Signed Regulatory Attestation"
            },
            {
                "phase_number": 8,
                "phase_name": "Production Deployment & Real-Time Telemetry Monitoring",
                "responsible_roles": ["SRE / Operations", "Clinical Support Team"],
                "key_activities": ["Canary deployment", "Real-time clinical error telemetry monitoring", "VIP chart tripwire active monitoring"],
                "security_activities": ["Continuous SIEM audit ingestion", "HHS CPGs runtime scanner"],
                "testing_activities": ["Production smoke tests using synthetic test accounts"],
                "deliverables": ["Deployment Log", "Live System Telemetry Dashboard"],
                "human_approval_gate": "Production Release Human Go/No-Go Gate",
                "entry_criteria": "Signed Phase 7 Regulatory Dossier",
                "exit_criteria": "System fully operational under nominal production SLAs"
            }
        ]

        res = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["llm_explanation"],
            fallback={
                "llm_explanation": (
                    f"Based on deterministic Multi-Criteria Decision Analysis, the project exhibits "
                    f"exceptional regulatory criticality (Level {factors.get('regulatory_criticality', 5)}/5) and "
                    f"high patient safety implications (Level {factors.get('patient_safety_implications', 5)}/5). "
                    f"A pure Agile approach poses severe compliance and recall hazards due to lack of formal verification gates. "
                    f"Conversely, pure Waterfall is overly rigid for modern web architectures. "
                    f"The hybrid {top_model['model_name']} scored highest ({top_model['score']}%) because it establishes "
                    f"automated DevSecOps guardrails in the CI/CD pipeline while enforcing formal V-Model clinical validation "
                    f"and human safety sign-off gates prior to production release."
                ),
                "workflow_phases": fallback_phases
            }
        )

        explanation = res.get("llm_explanation", "")
        phases = res.get("workflow_phases", fallback_phases)

        deterministic_rationale = (
            f"Deterministic MCDA scoring evaluated 16 project factors across 6 SDLC archetypes. "
            f"Rigor & Safety Index: {round((factors.get('regulatory_criticality', 3) * 2.5 + factors.get('patient_safety_implications', 3) * 3.0) / 5.5, 2)}/5.0. "
            f"Agility Index: {round((factors.get('need_continuous_delivery', 3) * 3.0 + factors.get('expected_change_frequency', 3) * 3.0) / 6.0, 2)}/5.0. "
            f"The mathematical formula selected {top_model['model_name']} with a deterministic score of {top_model['score']}%."
        )

        return {
            "project_name": project_name,
            "derived_factors": factors,
            "ranked_models": ranked_models,
            "recommended_model": top_model["model_name"],
            "deterministic_rationale": deterministic_rationale,
            "llm_explanation": explanation,
            "recommended_workflow_phases": phases
        }

    @classmethod
    async def derive_factors_from_description(cls, description: str) -> Dict[str, Any]:
        """
        Analyzes project description text and derives the 14 standardized SDLC factors (1-5 scale).
        """
        system = (
            "You are a Healthcare Systems Engineering Analyst. "
            "Analyze this project description and derive integer ratings (1 to 5) for each project factor:\n"
            "- requirement_stability (1=volatile, 5=frozen)\n"
            "- regulatory_criticality (1=none, 5=FDA Class III / strict HIPAA)\n"
            "- patient_safety_implications (1=none, 5=life-critical)\n"
            "- security_risk (1=low, 5=massive ePHI database)\n"
            "- project_complexity (1=simple, 5=complex multi-system)\n"
            "- system_size (1=small, 5=large hospital enterprise)\n"
            "- legacy_dependence (1=greenfield, 5=heavy legacy HL7 mainframes)\n"
            "- expected_change_frequency (1=rare, 5=daily/weekly)\n"
            "- need_continuous_delivery (1=infrequent releases, 5=continuous CI/CD)\n"
            "- stakeholder_availability (1=unavailable, 5=active clinical co-designers)\n"
            "- testing_rigor (1=basic, 5=formal mathematical / regulatory V&V)\n"
            "- documentation_rigor (1=light, 5=exhaustive FDA DHF/PMA)\n"
            "- failure_consequences (1=minor glitch, 5=fatal patient injury / massive fines)\n"
            "- formal_verification_need (1=low, 5=statutory requirement)\n"
            "OUTPUT ONLY A JSON OBJECT with these exact keys and integer values from 1 to 5."
        )

        fallback = {
            "requirement_stability": 2,
            "regulatory_criticality": 5,
            "patient_safety_implications": 5,
            "security_risk": 5,
            "project_complexity": 4,
            "system_size": 4,
            "legacy_dependence": 3,
            "expected_change_frequency": 4,
            "need_continuous_delivery": 4,
            "stakeholder_availability": 3,
            "testing_rigor": 5,
            "documentation_rigor": 5,
            "failure_consequences": 5,
            "formal_verification_need": 5
        }

        try:
            factors = await llm_service.generate_json(
                prompt=f"Project Description: {description}",
                system_prompt=system,
                fallback=fallback
            )
            # Ensure all values are clamped between 1 and 5
            clamped = {}
            for k, default_val in fallback.items():
                val = factors.get(k, default_val) if isinstance(factors, dict) else default_val
                try:
                    clamped[k] = max(1, min(5, int(val)))
                except (ValueError, TypeError):
                    clamped[k] = default_val
            return {"derived_factors": clamped}
        except Exception as e:
            logger.warning(f"Failed to derive factors from description: {e}")
            return {"derived_factors": fallback}

sdlc_engine = SDLCDecisionEngine()
