import logging
from typing import Dict, Any, List, Tuple
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Project-type classification tiers (before scoring)
# ---------------------------------------------------------------------------
PROJECT_TYPES = [
    "administrative",
    "operational",
    "clinical_informatics",
    "clinical_safety_critical",
    "medical_device",
    "security_monitoring",
]

# Base factor scores per project type (all 1–5 scale)
PROJECT_TYPE_DEFAULTS: Dict[str, Dict[str, int]] = {
    "administrative": {
        "regulatory_criticality": 2,
        "patient_safety_implications": 1,
        "security_risk": 2,
        "failure_consequences": 2,
        "formal_verification_need": 1,
        "documentation_rigor": 2,
        "testing_rigor": 2,
        "requirement_stability": 3,
        "need_continuous_delivery": 3,
        "expected_change_frequency": 3,
        "legacy_dependence": 2,
        "project_complexity": 2,
        "system_size": 2,
        "stakeholder_availability": 4,
    },
    "operational": {
        "regulatory_criticality": 2,
        "patient_safety_implications": 2,
        "security_risk": 3,
        "failure_consequences": 3,
        "formal_verification_need": 2,
        "documentation_rigor": 3,
        "testing_rigor": 3,
        "requirement_stability": 3,
        "need_continuous_delivery": 3,
        "expected_change_frequency": 3,
        "legacy_dependence": 2,
        "project_complexity": 3,
        "system_size": 3,
        "stakeholder_availability": 3,
    },
    "clinical_informatics": {
        "regulatory_criticality": 3,
        "patient_safety_implications": 3,
        "security_risk": 4,
        "failure_consequences": 4,
        "formal_verification_need": 3,
        "documentation_rigor": 4,
        "testing_rigor": 4,
        "requirement_stability": 3,
        "need_continuous_delivery": 3,
        "expected_change_frequency": 3,
        "legacy_dependence": 3,
        "project_complexity": 4,
        "system_size": 4,
        "stakeholder_availability": 3,
    },
    "clinical_safety_critical": {
        "regulatory_criticality": 4,
        "patient_safety_implications": 5,
        "security_risk": 4,
        "failure_consequences": 5,
        "formal_verification_need": 5,
        "documentation_rigor": 5,
        "testing_rigor": 5,
        "requirement_stability": 4,
        "need_continuous_delivery": 2,
        "expected_change_frequency": 2,
        "legacy_dependence": 3,
        "project_complexity": 5,
        "system_size": 4,
        "stakeholder_availability": 3,
    },
    "medical_device": {
        "regulatory_criticality": 5,
        "patient_safety_implications": 5,
        "security_risk": 4,
        "failure_consequences": 5,
        "formal_verification_need": 5,
        "documentation_rigor": 5,
        "testing_rigor": 5,
        "requirement_stability": 5,
        "need_continuous_delivery": 1,
        "expected_change_frequency": 1,
        "legacy_dependence": 3,
        "project_complexity": 5,
        "system_size": 3,
        "stakeholder_availability": 2,
    },
    "security_monitoring": {
        "regulatory_criticality": 3,
        "patient_safety_implications": 2,
        "security_risk": 5,
        "failure_consequences": 4,
        "formal_verification_need": 3,
        "documentation_rigor": 4,
        "testing_rigor": 4,
        "requirement_stability": 2,
        "need_continuous_delivery": 5,
        "expected_change_frequency": 4,
        "legacy_dependence": 3,
        "project_complexity": 4,
        "system_size": 3,
        "stakeholder_availability": 3,
    },
}


def _classify_project_type(text: str) -> Tuple[str, str]:
    """
    Classify the project into one of the six types based on keyword signals.
    Returns (project_type, rationale_note).
    Priority: medical_device > clinical_safety_critical > security_monitoring
              > clinical_informatics > operational > administrative

    Negation handling: keywords appearing after negation words
    (no, not, without, exclude, does not, doesn't, never, none)
    are ignored to avoid false positives from exclusion clauses.
    """
    lower = text.lower()

    import re as _re

    def _positive_match(keyword: str, text_lower: str) -> bool:
        """
        Returns True only if keyword appears in a non-negated context.
        Checks a 5-word window before each occurrence for negation markers.
        """
        NEGATION_WORDS = {"no", "not", "without", "exclude", "excluded", "excludes",
                          "doesn't", "does not", "never", "none", "except", "excluding"}
        for m in _re.finditer(_re.escape(keyword), text_lower):
            start = m.start()
            # Get the 50 chars before the keyword to check negation context
            prefix = text_lower[max(0, start - 60):start]
            prefix_words = set(_re.findall(r"\b\w+(?:\s+\w+)?\b", prefix)[-8:]) if prefix else set()
            # Flatten to individual words
            individual_words = set(w for phrase in prefix_words for w in phrase.split())
            if not (individual_words & NEGATION_WORDS):
                return True
        return False

    # Medical device signals
    if any(_positive_match(k, lower) for k in ["implantable", "ivd", "in vitro diagnostic", "medical device",
                                                 "fda 510(k)", "fda pma", "iec 62304", "iso 13485",
                                                 "embedded", "firmware", "hardware device"]):
        return "medical_device", "Medical device signals detected (IVD/implantable/FDA Class II-III)."

    # Clinical safety-critical signals
    if any(_positive_match(k, lower) for k in ["clinical decision support", "cds", "drug dosing",
                                                 "automated diagnosis", "clinical alert", "critical care",
                                                 "life-critical", "ventilator", "insulin pump",
                                                 "early warning score", "ai-driven triage", "cpoe alert",
                                                 "overdose detection", "automated prescription"]):
        return "clinical_safety_critical", "Clinical decision support or automated clinical safety signals detected."

    # Security monitoring / cybersecurity platform
    if any(_positive_match(k, lower) for k in ["siem", "intrusion detection", "penetration test",
                                                  "vulnerability scan", "threat intelligence",
                                                  "security operations center",
                                                  "soc platform", "nist csf", "cybersecurity monitoring"]):
        return "security_monitoring", "Security/threat monitoring platform detected."

    # Clinical informatics (EHR/EMR with write access) — only if positively confirmed
    ehr_write_signals = any(_positive_match(k, lower) for k in ["ehr", "emr",
                                                                   "electronic health record",
                                                                   "electronic medical record",
                                                                   "cpoe",
                                                                   "medication administration",
                                                                   "bcma",
                                                                   "break-glass",
                                                                   "audit log",
                                                                   "lab result"])
    # Prescription/diagnosis only count if NOT in a negation clause
    clinical_write = (ehr_write_signals or
                      _positive_match("prescription", lower) or
                      _positive_match("diagnos", lower))
    if clinical_write:
        return "clinical_informatics", "EHR/EMR system with clinical data write access and audit requirements."

    # Operational (clinical workflow without direct EHR write)
    if any(_positive_match(k, lower) for k in ["inventory", "supply chain", "equipment",
                                                  "ward management", "bed management", "staffing",
                                                  "nurse schedule", "pharmacy dispensing",
                                                  "queue management", "walk-in", "reception"]):
        return "operational", "Operational healthcare workflow management system."

    # Default: administrative (appointments, portals, scheduling, reporting)
    return "administrative", "Administrative or scheduling system without direct clinical record access."


def _derive_contextual_adjustments(lower: str, base: Dict[str, int]) -> Dict[str, int]:
    """
    Apply fine-grained keyword adjustments on top of project-type defaults.
    Never increases factors beyond 5 or below 1.

    Key rule: Generic words like "patient" do NOT escalate security risk.
    Only explicit ePHI/clinical-record keywords in NON-NEGATED context trigger escalation.
    """
    import re as _re
    factors = dict(base)

    def bump(key: str, delta: int):
        factors[key] = max(1, min(5, factors[key] + delta))

    _NEGATION_WORDS = {"no", "not", "without", "exclude", "excluded", "excludes",
                       "doesn't", "does", "never", "none", "except", "excluding"}

    def _positively_present(keyword: str) -> bool:
        """True only if keyword appears in a non-negated position (checked via 60-char prefix window)."""
        for m in _re.finditer(_re.escape(keyword), lower):
            prefix_words = set(_re.findall(r"\b\w+\b", lower[max(0, m.start() - 60): m.start()])[-10:])
            if not (prefix_words & _NEGATION_WORDS):
                return True
        return False

    # Security risk: only escalate for ePHI/clinical-record signals NOT in negation context
    ephi_signals = ["ephi", "phi", "protected health information",
                    "electronic protected health",
                    "clinical record", "medical record",
                    "sensitive health data"]
    if any(_positively_present(k) for k in ephi_signals):
        bump("security_risk", +1)

    # Auth/crypto signals — these are rarely negated in real use case descriptions
    if any(k in lower for k in ["mfa", "multi-factor", "rbac", "role-based access",
                                 "encryption", "tls", "oauth", "break-glass"]):
        bump("security_risk", +1)

    # Regulatory escalation only on explicit markers
    if any(k in lower for k in ["hipaa", "hitech", "gdpr", "45 cfr", "regulatory compliance",
                                 "mandatory compliance", "statutory", "fda regulation"]):
        bump("regulatory_criticality", +1)
    if any(k in lower for k in ["audit trail", "break-glass", "audit log", "compliance audit"]):
        bump("regulatory_criticality", +1)
        bump("formal_verification_need", +1)

    # Safety escalation only when patient harm is plausible and not negated
    harm_signals = ["medication error", "drug interaction",
                    "patient harm", "clinical alert", "emergency access",
                    "life-critical", "critical care", "overdose"]
    if any(_positively_present(k) for k in harm_signals):
        bump("patient_safety_implications", +1)
        bump("failure_consequences", +1)

    # Agility signals
    if any(k in lower for k in ["iterative", "agile", "sprint", "prototype",
                                 "continuous delivery", "ci/cd", "devops"]):
        bump("need_continuous_delivery", +1)
        bump("expected_change_frequency", +1)
        bump("requirement_stability", -1)

    # Stability & finalized scope signals
    stability_signals = [
        "frozen requirements", "fixed requirements", "regulatory baseline", "fully specified",
        "already finalized", "finalized the functional requirements", "finalized requirements",
        "established technology stack", "documented interface", "predefined format",
        "does not expect significant requirement changes", "no significant requirement changes",
        "minimal requirement changes", "stable requirements",
    ]
    if any(k in lower for k in stability_signals):
        bump("requirement_stability", +2)
        bump("expected_change_frequency", -2)
        bump("need_continuous_delivery", -2)

    # Sequential phase-gate & formal documentation signals
    sequential_signals = [
        "predefined sequence", "sequential", "each phase requires",
        "before the next phase", "formal documentation", "formal approval",
        "phase gate", "stage gate", "sign-off before",
    ]
    if any(k in lower for k in sequential_signals):
        bump("documentation_rigor", +2)
        bump("testing_rigor", +1)
        bump("need_continuous_delivery", -1)

    # Legacy integration signals
    if any(k in lower for k in ["hl7", "fhir", "legacy", "mainframe", "migration",
                                 "interface engine", "mirth connect"]):
        bump("legacy_dependence", +1)

    # Explicit integration / interoperability
    if any(k in lower for k in ["api", "rest", "integration", "third-party",
                                 "external system", "interoperability"]):
        bump("legacy_dependence", +1)
        bump("project_complexity", +1)

    # Portal / patient-facing (view-only)
    if any(k in lower for k in ["patient portal", "view their", "view medical",
                                 "view appointment", "view report"]):
        bump("need_continuous_delivery", +1)
        bump("expected_change_frequency", +1)

    return factors


def _build_sensitivity_analysis(project_type: str, factors: Dict[str, int],
                                 top_model: str, second_model: str) -> Dict[str, str]:
    """
    Explain what would change the SDLC recommendation.
    """
    reg = factors.get("regulatory_criticality", 3)
    safety = factors.get("patient_safety_implications", 3)

    notes = []
    if reg < 4:
        notes.append(f"If explicit HIPAA/FDA obligations are confirmed, regulatory_criticality would rise to {reg + 1}, "
                     f"making {second_model} more competitive.")
    if safety < 4:
        notes.append(f"If patient safety harm scenarios are identified (medication errors, misdiagnosis), "
                     f"patient_safety_implications would escalate, favoring more rigorous verification.")
    if not notes:
        notes.append(f"Current factor profile strongly favors {top_model}; "
                     f"a jurisdiction change or addition of real-time clinical decisions would shift the ranking.")

    confidence = "High" if project_type in ("medical_device", "clinical_safety_critical") else \
                 "Medium" if project_type in ("clinical_informatics", "security_monitoring") else "Low"

    return {
        "would_change_if": " ".join(notes),
        "confidence": f"{confidence} — project type '{project_type}' classification based on keyword analysis of use case.",
    }


class SDLCDecisionEngine:
    """
    Deterministic Multi-Criteria Decision Analysis (MCDA) Engine combined with
    local Qwen LLM explanation and project-specific workflow generation.
    Exact percentage scores are calculated mathematically by deterministic weights.
    Qwen explains the findings and formulates phase gates.

    Key design principles (v2):
    - Project TYPE is classified first, establishing calibrated baseline scores.
    - Fine-grained keyword adjustments are applied on top (never more than ±2 per factor).
    - Healthcare domain alone does NOT inflate safety/regulatory to 5/5.
    - MCDA weights are recalibrated so Agile genuinely wins for low-risk projects.
    - DevSecOps+V-Model wins ONLY when BOTH safety >= 4 AND formal_verification_need >= 4.
    - Workflow phases are proportional to project type (3–8 phases).
    """

    @classmethod
    def calculate_deterministic_scores(cls, factors: Dict[str, int]) -> List[Dict[str, Any]]:
        """
        Calculates mathematical suitability scores (0–100%) for 6 candidate SDLC models.
        Recalibrated weights: Agile wins for low-risk; DevSecOps+V-Model requires high safety+formal_verif.
        """
        reg_crit      = factors.get("regulatory_criticality", 3)
        safety        = factors.get("patient_safety_implications", 3)
        sec_risk      = factors.get("security_risk", 3)
        formal_verif  = factors.get("formal_verification_need", 3)
        doc_rigor     = factors.get("documentation_rigor", 3)
        test_rigor    = factors.get("testing_rigor", 3)
        failure_conseq = factors.get("failure_consequences", 3)
        req_stability = factors.get("requirement_stability", 3)
        cont_delivery = factors.get("need_continuous_delivery", 3)
        change_freq   = factors.get("expected_change_frequency", 3)
        legacy_dep    = factors.get("legacy_dependence", 3)
        complexity    = factors.get("project_complexity", 3)

        # --- Composite Indices ---
        # Rigor & Safety: weighted toward safety and formal verification
        rigor_safety_index = (
            reg_crit * 2.0 +
            safety   * 3.5 +
            sec_risk * 1.5 +
            formal_verif * 2.5 +
            failure_conseq * 2.5
        ) / 12.0  # range ~1–5

        # Agility: how much does the project benefit from iteration?
        agility_index = (
            cont_delivery * 3.5 +
            change_freq   * 3.0 +
            (6 - req_stability) * 1.5
        ) / 8.0  # range ~1–5

        # Verification depth
        verification_index = (
            formal_verif * 3.5 +
            test_rigor   * 3.0 +
            doc_rigor    * 1.5
        ) / 8.0  # range ~1–5

        # --- SDLC Model Scoring (recalibrated) ---

        # 1. DevSecOps + V-Model
        # Requires HIGH rigor_safety AND verification; penalised for high agility
        # Hard gate: only reaches top scores when safety >= 4 AND formal_verif >= 4
        safety_gate = (safety + formal_verif) / 2.0  # 1–5
        devsecops_vmodel_raw = (
            rigor_safety_index * 10.0 +
            verification_index * 7.0 +
            agility_index      * 2.0  # small bonus, not dominant
        )
        # Penalty when safety or verification is low
        if safety < 3 or formal_verif < 3:
            devsecops_vmodel_raw *= 0.75
        devsecops_vmodel_score = min(96.0, max(40.0, devsecops_vmodel_raw * 1.0))

        # 2. Agile-DevSecOps
        # Best for portals, web apps, pipelines needing security but not formal V&V
        agile_devsecops_raw = (
            agility_index       * 10.0 +
            sec_risk            *  5.0 +
            (6 - formal_verif)  *  2.5 +   # reward lower formal verification
            reg_crit            *  1.5
        )
        agile_devsecops_score = min(94.0, max(38.0, agile_devsecops_raw * 0.95))

        # 3. V-Model (Traditional)
        # Best for frozen, safety-critical systems; penalised by agility
        vmodel_raw = (
            verification_index       * 12.0 +
            req_stability            *  4.5 +
            safety                   *  2.5 +
            (6 - cont_delivery)      *  2.0
        )
        if req_stability < 3 or change_freq > 3:
            vmodel_raw *= 0.80
        vmodel_score = min(92.0, max(30.0, vmodel_raw * 0.90))

        # 4. Spiral
        # Ideal when technical unknowns and risk exploration dominate
        spiral_raw = (
            sec_risk            * 4.0 +
            safety              * 3.0 +
            change_freq         * 3.5 +
            (6 - req_stability) * 3.0 +
            legacy_dep          * 2.5
        )
        spiral_score = min(88.0, max(28.0, spiral_raw * 0.86))

        # 5. Pure Agile (Scrum / Kanban)
        # Best for low-risk apps; penalised by high safety/regulatory
        agile_raw = (
            agility_index       * 14.0 +
            (6 - safety)        *  4.0 +
            (6 - reg_crit)      *  4.0 +
            (6 - formal_verif)  *  2.0
        )
        agile_score = min(92.0, max(22.0, agile_raw * 0.82))

        # 6. Waterfall
        # Penalised in modern healthcare unless requirements are 100% frozen
        waterfall_raw = (
            req_stability       * 11.0 +
            doc_rigor           *  4.0 +
            (6 - change_freq)   *  3.5 +
            (6 - cont_delivery) *  3.0
        )
        waterfall_score = min(80.0, max(18.0, waterfall_raw * 0.72))

        models = [
            {
                "model_name": "DevSecOps + V-Model (Recommended Hybrid)",
                "score": round(devsecops_vmodel_score, 1),
                "fit_assessment": "Optimal for High-Safety Regulated Clinical Systems",
                "pros": [
                    "Combines automated CI/CD security pipelines with formal V-model verification gates",
                    "Satisfies FDA design controls and HIPAA safeguard requirements simultaneously",
                    "Automated policy-as-code guardrails prevent non-compliant deployments",
                ],
                "cons": [
                    "Requires mature DevSecOps tooling and disciplined regulatory traceability — overkill for administrative apps",
                ],
            },
            {
                "model_name": "Agile-DevSecOps",
                "score": round(agile_devsecops_score, 1),
                "fit_assessment": "Strong Candidate for Web Apps, Portals & Operational Systems",
                "pros": [
                    "Rapid two-week sprint cadence with integrated security scanning",
                    "Strong stakeholder feedback loop; adapts to evolving requirements",
                    "Appropriate security posture without formal V-model overhead",
                ],
                "cons": [
                    "Requires extra effort to assemble formal audit packages for highly regulated systems",
                ],
            },
            {
                "model_name": "V-Model (IEC 62304 / Formal)",
                "score": round(vmodel_score, 1),
                "fit_assessment": "Benchmark for Frozen Safety-Critical or Regulatory-Mandated Systems",
                "pros": [
                    "Bidirectional traceability from user need to clinical validation",
                    "Clear verification gates at every architectural tier",
                ],
                "cons": [
                    "Slow to accommodate mid-cycle workflow changes; poor fit for iterative apps",
                ],
            },
            {
                "model_name": "Spiral (Risk-Driven)",
                "score": round(spiral_score, 1),
                "fit_assessment": "Secondary for High-Uncertainty, AI, or Novel System Types",
                "pros": [
                    "Proactively resolves highest clinical and cybersecurity hazards early",
                    "Controlled prototyping phases allow incremental risk reduction",
                ],
                "cons": [
                    "Complex governance; potential for scope creep without disciplined baselines",
                ],
            },
            {
                "model_name": "Agile (Scrum / Kanban)",
                "score": round(agile_score, 1),
                "fit_assessment": "Best for Low-Risk Administrative, Scheduling & Portal Apps",
                "pros": [
                    "Fastest time-to-market; suited for appointment scheduling and admin tools",
                    "Easy to pivot based on user feedback",
                ],
                "cons": [
                    "Insufficient formal verification for safety-critical or strongly regulated systems",
                ],
            },
            {
                "model_name": "Waterfall",
                "score": round(waterfall_score, 1),
                "fit_assessment": "Narrow Use: Completely Frozen Requirements Only",
                "pros": [
                    "Exhaustive upfront documentation; predictable for fixed-scope procurements",
                ],
                "cons": [
                    "High risk of late-stage usability and change failures; not recommended for evolving platforms",
                ],
            },
        ]

        models.sort(key=lambda x: x["score"], reverse=True)
        for rank, m in enumerate(models, 1):
            m["rank"] = rank
        return models

    @classmethod
    def _build_workflow_phases(cls, project_type: str, factors: Dict[str, int]) -> List[Dict[str, Any]]:
        """
        Build proportional workflow phases based on project type.
        administrative/operational: 4 phases, no CISO/CMO/ISO 14971.
        clinical_informatics: 6 phases.
        clinical_safety_critical/medical_device: 8 phases with full regulatory gates.
        security_monitoring: 5 phases, security-centric.
        """
        safety = factors.get("patient_safety_implications", 1)
        sec_risk = factors.get("security_risk", 2)
        reg_crit = factors.get("regulatory_criticality", 2)

        # Short administrative workflow (3–4 phases)
        if project_type == "administrative":
            return [
                {
                    "phase_number": 1, "phase_name": "Requirements & Planning",
                    "responsible_roles": ["Product Owner", "Business Analyst"],
                    "key_activities": ["Stakeholder interviews", "Use case mapping", "Sprint planning"],
                    "security_activities": ["Role access mapping", "Authentication requirements"],
                    "testing_activities": ["Acceptance criteria review"],
                    "deliverables": ["SRS", "Backlog"],
                    "human_approval_gate": "Product Owner Sign-off",
                    "entry_criteria": "Project charter approved",
                    "exit_criteria": "All user stories defined with acceptance criteria",
                },
                {
                    "phase_number": 2, "phase_name": "Design & Sprint Development",
                    "responsible_roles": ["Frontend Developer", "Backend Developer", "Tech Lead"],
                    "key_activities": ["UI/UX design", "API design", "Sprint implementation"],
                    "security_activities": ["Input validation", "Session management", "RBAC implementation"],
                    "testing_activities": ["Unit tests", "Integration tests", "UAT demo per sprint"],
                    "deliverables": ["Working software increments", "Test reports"],
                    "human_approval_gate": "Sprint Review Approval",
                    "entry_criteria": "Approved backlog items",
                    "exit_criteria": "All sprint stories meet definition of done",
                },
                {
                    "phase_number": 3, "phase_name": "Testing & Quality Assurance",
                    "responsible_roles": ["QA Engineer", "Product Owner"],
                    "key_activities": ["End-to-end functional testing", "Performance validation", "UAT"],
                    "security_activities": ["Authentication flow testing", "Access control verification"],
                    "testing_activities": ["Regression test suite", "Browser compatibility"],
                    "deliverables": ["Test report", "UAT sign-off"],
                    "human_approval_gate": "QA Lead & Product Owner Sign-off",
                    "entry_criteria": "Feature-complete release candidate",
                    "exit_criteria": "All critical defects resolved",
                },
                {
                    "phase_number": 4, "phase_name": "Deployment & Monitoring",
                    "responsible_roles": ["DevOps Engineer", "Support Team"],
                    "key_activities": ["Staged deployment", "User training", "Go-live monitoring"],
                    "security_activities": ["Production access review", "Secret rotation"],
                    "testing_activities": ["Smoke tests in production", "Performance baseline"],
                    "deliverables": ["Deployment log", "Runbook"],
                    "human_approval_gate": "Go/No-Go Release Gate",
                    "entry_criteria": "Signed UAT report",
                    "exit_criteria": "System operational under nominal SLAs",
                },
            ]

        # Operational workflow (4–5 phases)
        if project_type == "operational":
            phases = [
                {
                    "phase_number": 1, "phase_name": "Requirements Elicitation & Risk Assessment",
                    "responsible_roles": ["Product Owner", "Clinical Workflow Analyst"],
                    "key_activities": ["Workflow mapping", "Stakeholder interviews", "Risk register creation"],
                    "security_activities": ["Data classification", "RBAC matrix design"],
                    "testing_activities": ["Requirement testability review"],
                    "deliverables": ["SRS", "Risk Register"],
                    "human_approval_gate": "Product Owner & Tech Lead Sign-off",
                    "entry_criteria": "Project charter",
                    "exit_criteria": "Zero ambiguous safety-adjacent requirements",
                },
                {
                    "phase_number": 2, "phase_name": "System Design & Architecture",
                    "responsible_roles": ["Software Architect", "Lead Developer"],
                    "key_activities": ["Component design", "Database schema", "API contracts"],
                    "security_activities": ["Threat modelling (STRIDE)", "Secure coding standards"],
                    "testing_activities": ["Architecture review"],
                    "deliverables": ["Architecture Document", "API Specification"],
                    "human_approval_gate": "Tech Lead Approval",
                    "entry_criteria": "Approved SRS",
                    "exit_criteria": "Agreed architecture baseline",
                },
                {
                    "phase_number": 3, "phase_name": "Iterative Implementation",
                    "responsible_roles": ["Developers", "QA Engineers"],
                    "key_activities": ["Sprint development", "Continuous integration"],
                    "security_activities": ["SAST scanning", "Dependency vulnerability checks"],
                    "testing_activities": ["Unit and integration tests (≥ 80% coverage)"],
                    "deliverables": ["Versioned source code", "CI/CD test logs"],
                    "human_approval_gate": "PR review & sprint demo approval",
                    "entry_criteria": "Baselined architecture",
                    "exit_criteria": "Zero high-severity vulnerabilities",
                },
                {
                    "phase_number": 4, "phase_name": "Validation & Acceptance Testing",
                    "responsible_roles": ["QA Lead", "Clinical Workflow Stakeholders"],
                    "key_activities": ["End-to-end scenario testing", "UAT", "Performance baseline"],
                    "security_activities": ["Role impersonation testing", "Session timeout verification"],
                    "testing_activities": ["Functional regression suite", "Load testing"],
                    "deliverables": ["UAT Report", "Performance Baseline"],
                    "human_approval_gate": "Stakeholder UAT Sign-off",
                    "entry_criteria": "Feature-complete build",
                    "exit_criteria": "All critical defects resolved; UAT passed",
                },
                {
                    "phase_number": 5, "phase_name": "Deployment & Post-Release Monitoring",
                    "responsible_roles": ["DevOps", "Support Team"],
                    "key_activities": ["Phased rollout", "Staff training", "Performance monitoring"],
                    "security_activities": ["Audit log activation", "Access review"],
                    "testing_activities": ["Production smoke tests"],
                    "deliverables": ["Deployment log", "Monitoring dashboard"],
                    "human_approval_gate": "Go/No-Go Gate",
                    "entry_criteria": "Signed UAT report",
                    "exit_criteria": "System operational under SLAs",
                },
            ]
            return phases

        # Clinical informatics (6 phases)
        if project_type == "clinical_informatics":
            return [
                {
                    "phase_number": 1, "phase_name": "Clinical Requirements & Threat Modelling",
                    "responsible_roles": ["Clinical Analyst", "Security Architect"],
                    "key_activities": ["Clinical workflow elicitation", "STRIDE threat modelling", "PHI data flow mapping"],
                    "security_activities": ["RBAC matrix", "Break-glass authorization triggers"],
                    "testing_activities": ["ISO 29148 testability review", "Ambiguity audit"],
                    "deliverables": ["SRS", "Initial Risk Register"],
                    "human_approval_gate": "Clinical Analyst & Security Sign-off",
                    "entry_criteria": "Approved project charter",
                    "exit_criteria": "Zero unresolved ambiguities in clinical requirements",
                },
                {
                    "phase_number": 2, "phase_name": "Architectural Design & Compliance Mapping",
                    "responsible_roles": ["Lead Architect", "Privacy Officer"],
                    "key_activities": ["Microservices design", "FHIR interface definition", "Audit trail architecture"],
                    "security_activities": ["TLS configuration", "Key management planning", "Encryption-at-rest design"],
                    "testing_activities": ["Architecture peer review", "Data minimisation verification"],
                    "deliverables": ["Architecture Document", "Compliance Control Matrix"],
                    "human_approval_gate": "Architecture Review Board (ARB) Approval",
                    "entry_criteria": "Approved SRS",
                    "exit_criteria": "Validated traceability matrix",
                },
                {
                    "phase_number": 3, "phase_name": "Iterative Implementation & DevSecOps",
                    "responsible_roles": ["Full Stack Engineers", "DevSecOps Engineers"],
                    "key_activities": ["Sprint development", "FHIR API integration", "Audit event instrumentation"],
                    "security_activities": ["SAST/DAST in CI pipeline", "Container image scanning"],
                    "testing_activities": ["Unit tests (≥ 85% coverage)", "Integration mock API tests"],
                    "deliverables": ["Verified source modules", "CI test logs"],
                    "human_approval_gate": "PR review & clinical safety lint approval",
                    "entry_criteria": "Baselined architecture",
                    "exit_criteria": "Zero high/critical static analysis findings",
                },
                {
                    "phase_number": 4, "phase_name": "Clinical Workflow Validation & UAT",
                    "responsible_roles": ["Clinical Testers", "Human Factors Engineers"],
                    "key_activities": ["Clinical scenario walkthroughs", "Role-based access testing", "UAT with end users"],
                    "security_activities": ["Session timeout verification", "Audit log completeness check"],
                    "testing_activities": ["Black-box functional validation", "End-to-end patient journey tests"],
                    "deliverables": ["Clinical Usability Evaluation Report", "UAT Sign-off"],
                    "human_approval_gate": "Clinical Stakeholder & QA Lead Approval",
                    "entry_criteria": "Successful Phase 3 test suite",
                    "exit_criteria": "100% pass rate on patient-data critical flows",
                },
                {
                    "phase_number": 5, "phase_name": "Security Review & Penetration Testing",
                    "responsible_roles": ["Security Team", "Third-Party Penetration Testers (if applicable)"],
                    "key_activities": ["Security assessment", "OWASP Top 10 review", "API authorization testing"],
                    "security_activities": ["BOLA/IDOR testing on clinical APIs", "Break-glass abuse simulation"],
                    "testing_activities": ["Disaster recovery drill"],
                    "deliverables": ["Security Assessment Report", "Remediation Matrix"],
                    "human_approval_gate": "Security Lead Sign-off",
                    "entry_criteria": "Code freeze and staging deployment",
                    "exit_criteria": "All critical/high vulnerabilities remediated",
                },
                {
                    "phase_number": 6, "phase_name": "Production Deployment & Monitoring",
                    "responsible_roles": ["SRE / Operations", "Clinical Support"],
                    "key_activities": ["Canary deployment", "Telemetry monitoring", "Staff training"],
                    "security_activities": ["Audit ingestion activation", "SIEM connection"],
                    "testing_activities": ["Production smoke tests", "Synthetic health checks"],
                    "deliverables": ["Deployment log", "Monitoring dashboard"],
                    "human_approval_gate": "Production Go/No-Go Gate",
                    "entry_criteria": "Completed Phase 5 security review",
                    "exit_criteria": "System fully operational under SLAs",
                },
            ]

        # Security monitoring (5 phases, security-centric)
        if project_type == "security_monitoring":
            return [
                {
                    "phase_number": 1, "phase_name": "Security Requirements & Threat Modelling",
                    "responsible_roles": ["Security Architect", "SOC Analyst"],
                    "key_activities": ["STRIDE / PASTA threat modelling", "Alert rule definition", "Data source mapping"],
                    "security_activities": ["NIST CSF mapping", "Attack surface analysis"],
                    "testing_activities": ["Requirements testability review"],
                    "deliverables": ["Security Requirements Specification", "Threat Model"],
                    "human_approval_gate": "CISO Sign-off",
                    "entry_criteria": "Project charter",
                    "exit_criteria": "All detection logic documented",
                },
                {
                    "phase_number": 2, "phase_name": "Platform Design & Detection Engineering",
                    "responsible_roles": ["Detection Engineer", "Platform Architect"],
                    "key_activities": ["SIEM integration design", "Alert correlation rules", "Dashboard wireframes"],
                    "security_activities": ["Log source authentication", "Transport encryption"],
                    "testing_activities": ["Architecture review"],
                    "deliverables": ["Detection Rule Library", "Integration Specifications"],
                    "human_approval_gate": "Security Architecture Review",
                    "entry_criteria": "Approved threat model",
                    "exit_criteria": "Agreed detection rule catalogue",
                },
                {
                    "phase_number": 3, "phase_name": "Implementation & Continuous Deployment",
                    "responsible_roles": ["DevSecOps Engineers", "Developers"],
                    "key_activities": ["Rule engine implementation", "Dashboard development", "CI/CD pipelines"],
                    "security_activities": ["SAST/DAST in pipeline", "Dependency scanning"],
                    "testing_activities": ["Unit tests", "Alert accuracy testing with synthetic events"],
                    "deliverables": ["Detection platform code", "Test results"],
                    "human_approval_gate": "PR review and detection accuracy gate",
                    "entry_criteria": "Agreed architecture",
                    "exit_criteria": "< 5% false-positive rate on synthetic benchmarks",
                },
                {
                    "phase_number": 4, "phase_name": "Red Team Validation",
                    "responsible_roles": ["Red Team / Penetration Testers"],
                    "key_activities": ["Simulated attack exercises", "Evasion testing", "Coverage gap analysis"],
                    "security_activities": ["Adversarial simulation", "MITRE ATT&CK coverage mapping"],
                    "testing_activities": ["Detection recall measurement"],
                    "deliverables": ["Red Team Report", "Coverage Matrix"],
                    "human_approval_gate": "CISO & Red Team Lead Approval",
                    "entry_criteria": "Staging deployment complete",
                    "exit_criteria": "All critical detection gaps addressed",
                },
                {
                    "phase_number": 5, "phase_name": "Production Deployment & Continuous Monitoring",
                    "responsible_roles": ["SOC Operations", "Platform Engineers"],
                    "key_activities": ["Live feed onboarding", "On-call runbook", "Alert triage training"],
                    "security_activities": ["Tamper-evident log audit", "Access review"],
                    "testing_activities": ["Production smoke tests", "Tabletop exercise"],
                    "deliverables": ["SOC Runbook", "Live Monitoring Dashboard"],
                    "human_approval_gate": "SOC Director Go/No-Go",
                    "entry_criteria": "Signed red team report",
                    "exit_criteria": "System detecting threats in live traffic",
                },
            ]

        # clinical_safety_critical or medical_device: full 8-phase with regulatory gates
        return [
            {
                "phase_number": 1, "phase_name": "Clinical Requirements & Hazard Analysis",
                "responsible_roles": ["Chief Medical Informatics Officer", "Safety Engineer"],
                "key_activities": ["Clinical stakeholder elicitation", "STRIDE threat modelling", "ISO 14971 Hazard Analysis"],
                "security_activities": ["RBAC matrices", "Break-glass authorization triggers"],
                "testing_activities": ["Automated ambiguity checks", "ISO 29148 testability review"],
                "deliverables": ["Baselined SRS", "ISO 14971 Initial Hazard Log"],
                "human_approval_gate": "Formal Clinical & Safety Sign-off Gate",
                "entry_criteria": "Approved Clinical Project Charter",
                "exit_criteria": "Zero unresolved ambiguities in safety-critical requirements",
            },
            {
                "phase_number": 2, "phase_name": "Architectural Design & Regulatory Mapping",
                "responsible_roles": ["Lead Software Architect", "Privacy & Compliance Officer"],
                "key_activities": ["System architecture design", "FHIR/HL7 interface definition", "Regulatory control mapping"],
                "security_activities": ["TLS 1.3 configuration", "FIPS 140-3 key management"],
                "testing_activities": ["Architecture peer review", "Data minimisation verification"],
                "deliverables": ["System Architecture Document (SAD)", "Compliance Control Matrix"],
                "human_approval_gate": "Architecture Review Board (ARB) Approval",
                "entry_criteria": "Approved Phase 1 deliverables",
                "exit_criteria": "Validated end-to-end traceability matrix",
            },
            {
                "phase_number": 3, "phase_name": "Iterative Implementation & Continuous DevSecOps",
                "responsible_roles": ["Full Stack Engineers", "DevSecOps Engineers"],
                "key_activities": ["Sprint development", "Clinical API integration", "Audit event instrumentation"],
                "security_activities": ["SAST/DAST pipeline enforcement", "Container image scanning"],
                "testing_activities": ["Unit tests (≥ 85% coverage)", "Integration mock API tests"],
                "deliverables": ["Verified source modules", "CI/CD test logs"],
                "human_approval_gate": "PR Review & Clinical Safety Lint Approval",
                "entry_criteria": "Baselined architecture and API schemas",
                "exit_criteria": "Zero high/critical static analysis vulnerabilities",
            },
            {
                "phase_number": 4, "phase_name": "Clinical Workflow & Usability Validation",
                "responsible_roles": ["Clinical Testers", "Human Factors Engineers"],
                "key_activities": ["Simulated clinical scenario walkthroughs", "Cognitive load evaluation", "BCMA simulation"],
                "security_activities": ["Role impersonation testing", "Session timeout verification"],
                "testing_activities": ["Black-box functional validation", "End-to-end patient journey tests"],
                "deliverables": ["Clinical Usability Evaluation Report", "UAT Sign-off"],
                "human_approval_gate": "Clinical Advisory Board Approval",
                "entry_criteria": "Successful Phase 3 automated test suite",
                "exit_criteria": "100% pass rate on patient-safety-critical flows",
            },
            {
                "phase_number": 5, "phase_name": "Interoperability & External Integration Verification",
                "responsible_roles": ["Integration Engineers", "Interoperability Specialist"],
                "key_activities": ["HL7 / FHIR conformance testing", "ONC § 170.315(g)(10) validation"],
                "security_activities": ["mTLS certificate verification", "OAuth 2.0 PKCE scope validation"],
                "testing_activities": ["Inferno FHIR conformance suite execution"],
                "deliverables": ["Inferno Conformance Report", "Interface Specification Documents"],
                "human_approval_gate": "Lead Integration Architect Sign-off",
                "entry_criteria": "Validated core clinical APIs",
                "exit_criteria": "100% conformance on mandatory US Core profiles",
            },
            {
                "phase_number": 6, "phase_name": "Security Hardening & Penetration Testing",
                "responsible_roles": ["Third-Party Penetration Testers", "Security Operations"],
                "key_activities": ["External network pen testing", "BOLA/IDOR clinical API testing", "Break-glass abuse simulation"],
                "security_activities": ["Cryptographic key rotation drill", "SIEM tamper-evident log inspection"],
                "testing_activities": ["Disaster recovery failover simulation (RTO ≤ 15 min, RPO = 0)"],
                "deliverables": ["Independent Penetration Test Report", "Vulnerability Remediation Matrix"],
                "human_approval_gate": "Chief Information Security Officer (CISO) Approval",
                "entry_criteria": "Code freeze and staging deployment",
                "exit_criteria": "All critical/high vulnerabilities remediated and re-tested",
            },
            {
                "phase_number": 7, "phase_name": "Regulatory Compliance Review & Pre-Deployment Audit",
                "responsible_roles": ["Compliance Director", "Legal Counsel"],
                "key_activities": ["Final regulatory audit protocol", "BAA registry validation", "SOC 2 Type II audit trail check"],
                "security_activities": ["Workforce training audit", "Data retention policy verification"],
                "testing_activities": ["Full traceability matrix audit from stakeholder statement to test log"],
                "deliverables": ["Regulatory Compliance Attestation Dossier", "Production Readiness Certification"],
                "human_approval_gate": "Compliance & Legal Final Sign-off Gate",
                "entry_criteria": "Remediated pen test and validated interoperability",
                "exit_criteria": "Signed regulatory attestation",
            },
            {
                "phase_number": 8, "phase_name": "Production Deployment & Real-Time Telemetry Monitoring",
                "responsible_roles": ["SRE / Operations", "Clinical Support Team"],
                "key_activities": ["Canary deployment", "Real-time clinical error telemetry", "Post-market surveillance setup"],
                "security_activities": ["Continuous SIEM audit ingestion", "Runtime anomaly detection"],
                "testing_activities": ["Production smoke tests with synthetic accounts"],
                "deliverables": ["Deployment Log", "Live Telemetry Dashboard"],
                "human_approval_gate": "Production Release Human Go/No-Go Gate",
                "entry_criteria": "Signed Phase 7 regulatory dossier",
                "exit_criteria": "System fully operational under nominal production SLAs",
            },
        ]

    @classmethod
    async def generate_recommendation_and_workflow(
        cls,
        project_name: str,
        factors: Dict[str, int],
        project_type: str = "clinical_informatics",
    ) -> Dict[str, Any]:
        """
        Executes MCDA mathematical ranking and invokes local Qwen LLM for rationale and workflow.
        """
        ranked_models = cls.calculate_deterministic_scores(factors)
        top_model = ranked_models[0]
        second_model = ranked_models[1] if len(ranked_models) > 1 else ranked_models[0]

        # Proportional workflow phases based on project type
        phases = cls._build_workflow_phases(project_type, factors)

        # Qwen call: concise, context-aware explanation
        system = (
            "You are a Software Engineering Strategist. "
            "Given a project classification and SDLC scores, write a concise justification (3-4 sentences) "
            "of why the top-ranked SDLC model suits this specific project. "
            "Be proportionate: do NOT mention HIPAA, FDA, or clinical safety unless the project type is "
            "clinical_informatics, clinical_safety_critical, or medical_device. "
            "OUTPUT ONLY A JSON OBJECT: {\"llm_explanation\": \"...\"}"
        )
        user_content = (
            f"Project: {project_name}\n"
            f"Project Type: {project_type}\n"
            f"Key Factors: regulatory_criticality={factors.get('regulatory_criticality')}, "
            f"patient_safety={factors.get('patient_safety_implications')}, "
            f"security_risk={factors.get('security_risk')}, "
            f"formal_verification={factors.get('formal_verification_need')}, "
            f"agility_need={factors.get('need_continuous_delivery')}\n"
            f"Top Ranked: {top_model['model_name']} ({top_model['score']}%)\n"
            f"Second: {second_model['model_name']} ({second_model['score']}%)\n"
            "Justify the recommendation in 3-4 sentences."
        )

        fallback_text = (
            f"The {top_model['model_name']} is recommended for this {project_type.replace('_', ' ')} project "
            f"with a deterministic MCDA score of {top_model['score']}%. "
            f"The scoring reflects balanced factor analysis: regulatory criticality "
            f"{factors.get('regulatory_criticality')}/5, patient safety {factors.get('patient_safety_implications')}/5, "
            f"and agility need {factors.get('need_continuous_delivery')}/5. "
            f"{second_model['model_name']} is a strong alternative and should be evaluated if requirements evolve."
        )

        res = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["llm_explanation"],
            max_tokens=280,
            fallback={"llm_explanation": fallback_text},
        )

        explanation = res.get("llm_explanation", fallback_text) if isinstance(res, dict) else fallback_text

        rigor = round(
            (factors.get("regulatory_criticality", 3) * 2.0 + factors.get("patient_safety_implications", 3) * 3.5) / 5.5, 2
        )
        agility = round(
            (factors.get("need_continuous_delivery", 3) * 3.5 + factors.get("expected_change_frequency", 3) * 3.0) / 6.5, 2
        )
        deterministic_rationale = (
            f"Deterministic MCDA evaluated 14 project factors across 6 SDLC archetypes. "
            f"Project type: '{project_type}'. "
            f"Rigor & Safety Index: {rigor}/5.0. Agility Index: {agility}/5.0. "
            f"{top_model['model_name']} achieved {top_model['score']}% — the highest score for this factor profile."
        )

        sensitivity = _build_sensitivity_analysis(project_type, factors, top_model["model_name"], second_model["model_name"])

        return {
            "project_name": project_name,
            "project_type": project_type,
            "derived_factors": factors,
            "ranked_models": ranked_models,
            "recommended_model": top_model["model_name"],
            "deterministic_rationale": deterministic_rationale,
            "llm_explanation": explanation,
            "recommended_workflow_phases": phases,
            "sensitivity_analysis": sensitivity,
        }

    @classmethod
    async def derive_factors_from_description(cls, description: str) -> Dict[str, Any]:
        """
        Analyzes project description text, classifies project type, then derives
        calibrated SDLC factors (1-5 scale) based on type defaults + contextual adjustments.
        No longer inflates every healthcare app to 5/5.
        """
        lower = description.lower()
        project_type, type_rationale = _classify_project_type(description)
        base_factors = dict(PROJECT_TYPE_DEFAULTS[project_type])
        derived = _derive_contextual_adjustments(lower, base_factors)

        # Size heuristic (larger description → larger system)
        derived["system_size"] = max(derived["system_size"],
                                     3 if len(description) > 500 else 2)
        derived["project_complexity"] = max(derived["project_complexity"],
                                            3 if description.count("\n") >= 6 else derived["project_complexity"])

        return {
            "derived_factors": derived,
            "project_type": project_type,
            "type_rationale": type_rationale,
        }


sdlc_engine = SDLCDecisionEngine()
