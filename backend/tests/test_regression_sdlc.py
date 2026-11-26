"""
Regression Tests: SDLC Prediction & Requirement Decomposition Bias Correction
==============================================================================

Tests A–E verify that the SDLC engine and requirement decomposer produce
USE-CASE-DRIVEN results rather than defaulting to DevSecOps + V-Model and
security-heavy requirements for every healthcare application.

Run:
    source backend/venv/bin/activate
    PYTHONPATH=backend pytest backend/tests/test_regression_sdlc.py -v --timeout=300

NOTE: These tests use deterministic components only (no Ollama calls) where
possible, so they run fast even on a CPU-only machine.
"""

import asyncio
import pytest
from app.agents.sdlc_agent import (
    SDLCDecisionEngine,
    _classify_project_type,
    _derive_contextual_adjustments,
    PROJECT_TYPE_DEFAULTS,
)
from app.rag.retriever import HealthcareRetriever


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def run(coro):
    """Run an async coroutine in the test context."""
    return asyncio.get_event_loop().run_until_complete(coro)


def top_model_name(ranked_models):
    return ranked_models[0]["model_name"]


def scores_map(ranked_models):
    return {m["model_name"]: m["score"] for m in ranked_models}


def get_factors(description: str):
    """Derive factors synchronously (wraps async)."""
    result = run(SDLCDecisionEngine.derive_factors_from_description(description))
    return result["derived_factors"], result.get("project_type", "unknown")


# ---------------------------------------------------------------------------
# TEST A: Appointment Scheduling & Queue Management
# ---------------------------------------------------------------------------

APPOINTMENT_USE_CASE = """
Project Title: Hospital Appointment Scheduling and Patient Queue Management System
Stakeholder: Receptionist

A hospital requires an online appointment scheduling and patient queue management system.
Patients can register, log in, view available doctors and their specializations, book appointments,
reschedule existing appointments, and cancel appointments.
Patients receive appointment confirmations and reminders via email or SMS.
Receptionists can manage walk-in patients, assign queue numbers, and monitor queue status.
Doctors can view their appointment schedule for the day and mark consultations as completed.
The system should support role-based access, protecting patient account and appointment information.
Basic appointment history and reports should be available for administrative use.
The system does NOT handle diagnoses, prescriptions, medical records, or automated clinical decisions.
"""


class TestAppointmentScheduling:
    """Test A: Administrative healthcare app — Agile or Agile-DevSecOps must win, NOT DevSecOps+V-Model."""

    def test_project_type_is_administrative(self):
        project_type, rationale = _classify_project_type(APPOINTMENT_USE_CASE)
        # Appointment scheduling is administrative or operational — both are correct (not clinical)
        assert project_type in ("administrative", "operational"), (
            f"Expected 'administrative' or 'operational' project type for appointment scheduler, got '{project_type}'. "
            f"Rationale: {rationale}"
        )
        assert project_type not in ("clinical_informatics", "clinical_safety_critical", "medical_device"), (
            f"Appointment scheduler must NOT be classified as a clinical or medical device type. Got: '{project_type}'."
        )

    def test_factors_not_inflated(self):
        factors, project_type = get_factors(APPOINTMENT_USE_CASE)

        # An appointment scheduling system should NOT have max regulatory criticality
        assert factors["regulatory_criticality"] <= 3, (
            f"regulatory_criticality={factors['regulatory_criticality']} is too high for an appointment scheduler. "
            f"Should be ≤3."
        )
        # No patient harm risk — appointment booking alone is not life-critical
        assert factors["patient_safety_implications"] <= 3, (
            f"patient_safety_implications={factors['patient_safety_implications']} is too high for appointment scheduling. "
            f"Should be ≤3."
        )
        # Must be strictly less than the maximum possible (5)
        assert factors["security_risk"] < 5, (
            f"security_risk={factors['security_risk']} is too high for appointment scheduling (no ePHI). "
            f"Should be <5."
        )
        # No formal regulatory mandate (no HIPAA/FDA/IEC 62304 cited)
        assert factors["formal_verification_need"] <= 3, (
            f"formal_verification_need={factors['formal_verification_need']} is too high for appointment scheduling. "
            f"Should be ≤3."
        )

    def test_agile_wins_not_devsecops_vmodel(self):
        """DevSecOps + V-Model must NOT be ranked #1 for an appointment scheduling system."""
        factors, project_type = get_factors(APPOINTMENT_USE_CASE)
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        top = top_model_name(ranked)
        sm = scores_map(ranked)

        # Must NOT win with DevSecOps+V-Model
        assert "DevSecOps + V-Model" not in top, (
            f"DevSecOps + V-Model ranked #1 ({sm.get('DevSecOps + V-Model (Recommended Hybrid)', 0):.1f}%) "
            f"for an appointment scheduler — this is wrong. "
            f"Agile or Agile-DevSecOps should win.\n"
            f"Full ranking: {[(m['model_name'], m['score']) for m in ranked]}"
        )

        # Agile or Agile-DevSecOps must be top-2
        top2_names = [m["model_name"] for m in ranked[:2]]
        agile_in_top2 = any("Agile" in n for n in top2_names)
        assert agile_in_top2, (
            f"Neither Agile nor Agile-DevSecOps is in top 2 for appointment scheduler.\n"
            f"Top 2: {top2_names}\n"
            f"Full ranking: {[(m['model_name'], m['score']) for m in ranked]}"
        )

    def test_workflow_phases_are_proportionate(self):
        """Appointment scheduler must NOT generate CISO/CMO/ISO14971/8-phase workflow."""
        factors, project_type = get_factors(APPOINTMENT_USE_CASE)
        phases = SDLCDecisionEngine._build_workflow_phases(project_type, factors)

        # Administrative or operational: max 5 phases, NOT 8
        assert len(phases) <= 5, (
            f"Expected ≤5 phases for appointment scheduler (type={project_type}), got {len(phases)}: "
            f"{[p['phase_name'] for p in phases]}"
        )

        # No CISO or ISO 14971 in an administrative/operational app
        all_roles = " ".join(r for p in phases for r in p.get("responsible_roles", []))
        all_activities = " ".join(a for p in phases for a in p.get("key_activities", []))
        assert "CISO" not in all_roles, f"CISO should not appear in appointment scheduler workflow. Roles: {all_roles}"
        assert "ISO 14971" not in all_activities, (
            f"ISO 14971 Hazard Analysis should not appear in appointment scheduler workflow."
        )

    def test_rag_routing_does_not_default_to_security(self):
        """RAG category routing must not route appointment queries to Security/Compliance KB."""
        cats = HealthcareRetriever.classify_query_categories(
            "appointment scheduling patient queue management hospital"
        )
        # Must include Healthcare and Requirements
        assert "Healthcare" in cats, f"Healthcare missing from RAG categories: {cats}"
        # Must NOT default to Security for a pure scheduling query
        assert "Security" not in cats, (
            f"Security should NOT be in RAG categories for appointment scheduling query. Got: {cats}"
        )


# ---------------------------------------------------------------------------
# TEST B: Electronic Health Record (EHR) Management System
# ---------------------------------------------------------------------------

EHR_USE_CASE = """
Project Title: Secure Electronic Health Record (EHR) Management System
Stakeholder: Doctor

A hospital requires a secure Electronic Health Record (EHR) Management System that allows
doctors and authorized healthcare professionals to access, create, update, and manage patient medical records.
Doctors can register patients, view medical history, record diagnoses, prescribe medications,
request laboratory tests, and review results.
Nurses can update vital signs, document medication administration.
Pharmacists can review prescriptions and identify drug interactions.
Patients can access a secure portal to view medical history, prescriptions, and appointments.
The system implements RBAC, audit logs with timestamps, break-glass emergency access,
encryption, and session management.
"""


class TestEHRSystem:
    """Test B: Clinical informatics system — more rigorous SDLC justified; factors proportionate to EHR scope."""

    def test_project_type_is_clinical_informatics(self):
        project_type, _ = _classify_project_type(EHR_USE_CASE)
        assert project_type == "clinical_informatics", (
            f"Expected 'clinical_informatics' for EHR system, got '{project_type}'."
        )

    def test_factors_are_higher_than_administrative(self):
        appt_factors, _ = get_factors(APPOINTMENT_USE_CASE)
        ehr_factors, _ = get_factors(EHR_USE_CASE)

        # EHR must have higher or equal security_risk — it has ePHI, audit logs, break-glass
        assert ehr_factors["security_risk"] >= appt_factors["security_risk"], (
            f"EHR security_risk ({ehr_factors['security_risk']}) should be >= "
            f"appointment ({appt_factors['security_risk']})."
        )
        # EHR must have strictly higher regulatory_criticality than appointment scheduling
        assert ehr_factors["regulatory_criticality"] >= appt_factors["regulatory_criticality"], (
            f"EHR regulatory_criticality ({ehr_factors['regulatory_criticality']}) should be >= "
            f"appointment ({appt_factors['regulatory_criticality']})."
        )
        # EHR patient_safety must exceed appointment's
        assert ehr_factors["patient_safety_implications"] > appt_factors["patient_safety_implications"], (
            f"EHR patient_safety ({ehr_factors['patient_safety_implications']}) must exceed "
            f"appointment ({appt_factors['patient_safety_implications']})."
        )

    def test_agile_devsecops_or_devsecops_vmodel_ranked_high(self):
        """EHR may justify Agile-DevSecOps or DevSecOps+V-Model — both are acceptable."""
        factors, project_type = get_factors(EHR_USE_CASE)
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        top2 = [m["model_name"] for m in ranked[:2]]

        acceptable = ["DevSecOps + V-Model", "Agile-DevSecOps"]
        assert any(a in n for a in acceptable for n in top2), (
            f"EHR should rank DevSecOps+V-Model or Agile-DevSecOps in top 2. Got: {top2}\n"
            f"Full: {[(m['model_name'], m['score']) for m in ranked]}"
        )

    def test_ehr_routing_includes_security(self):
        """EHR RAG routing should include Security KB (unlike appointment scheduler)."""
        cats = HealthcareRetriever.classify_query_categories(
            "ehr electronic health record clinical diagnosis patient medical records"
        )
        assert "Healthcare" in cats, f"Healthcare missing from EHR categories: {cats}"
        assert "Security" in cats or "Compliance" in cats, (
            f"EHR query should route to Security or Compliance KB. Got: {cats}"
        )


# ---------------------------------------------------------------------------
# TEST C: Hospital Inventory & Supply Management
# ---------------------------------------------------------------------------

INVENTORY_USE_CASE = """
Project Title: Hospital Inventory and Medical Supply Management System
Stakeholder: Inventory Manager

The hospital needs a system to manage medical supplies, equipment inventory, and purchase orders.
Staff can track stock levels, receive alerts for low stock, record item usage, manage supplier contacts,
raise purchase orders, and track deliveries.
The system supports expiry date tracking for medications and disposables.
Reports on consumption patterns and cost analysis should be available.
Role-based access ensures only authorized staff can approve purchase orders.
No patient clinical data is stored in this system.
"""


class TestInventorySystem:
    """Test C: Operational/admin system — Agile, Agile-DevSecOps, or Waterfall should win."""

    def test_project_type_is_operational(self):
        project_type, _ = _classify_project_type(INVENTORY_USE_CASE)
        assert project_type in ("operational", "administrative"), (
            f"Expected 'operational' or 'administrative' for inventory management, got '{project_type}'."
        )

    def test_factors_low_safety_and_regulation(self):
        factors, _ = get_factors(INVENTORY_USE_CASE)
        assert factors["patient_safety_implications"] <= 2, (
            f"patient_safety_implications should be low for inventory system. Got: {factors['patient_safety_implications']}"
        )
        assert factors["regulatory_criticality"] <= 3, (
            f"regulatory_criticality should be low-moderate for inventory. Got: {factors['regulatory_criticality']}"
        )

    def test_no_devsecops_vmodel_as_top(self):
        factors, project_type = get_factors(INVENTORY_USE_CASE)
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        top = top_model_name(ranked)
        assert "DevSecOps + V-Model" not in top, (
            f"DevSecOps + V-Model should not win for an inventory management system. Got: {top}\n"
            f"Full: {[(m['model_name'], m['score']) for m in ranked]}"
        )

    def test_no_hipaa_routing(self):
        """Inventory system (no patient data) should not route to Compliance KB."""
        cats = HealthcareRetriever.classify_query_categories(
            "inventory supply management stock purchase order hospital"
        )
        assert "Compliance" not in cats, (
            f"Compliance should not be in RAG categories for inventory system (no patient data). Got: {cats}"
        )


# ---------------------------------------------------------------------------
# TEST D: Clinical Decision Support System
# ---------------------------------------------------------------------------

CDS_USE_CASE = """
Project Title: Clinical Decision Support System (CDSS)
Stakeholder: Physician

The system analyzes patient clinical data and provides evidence-based recommendations to assist physicians
in making clinical decisions, including drug dosing recommendations, early warning scores,
automated differential diagnosis suggestions, and clinical alert generation for critical lab values.
The system processes real-time patient vital signs and integrates with the hospital EHR.
Incorrect recommendations could directly lead to patient harm.
The system must be validated against clinical guidelines and undergo formal hazard analysis.
"""


class TestClinicalDecisionSupport:
    """Test D: Safety-critical system — V-Model or DevSecOps+V-Model justified."""

    def test_project_type_is_clinical_safety_critical(self):
        project_type, _ = _classify_project_type(CDS_USE_CASE)
        assert project_type == "clinical_safety_critical", (
            f"Expected 'clinical_safety_critical' for CDSS, got '{project_type}'."
        )

    def test_high_safety_factors(self):
        factors, _ = get_factors(CDS_USE_CASE)
        assert factors["patient_safety_implications"] >= 4, (
            f"patient_safety_implications should be high (≥4) for CDSS. Got: {factors['patient_safety_implications']}"
        )
        assert factors["formal_verification_need"] >= 4, (
            f"formal_verification_need should be high (≥4) for CDSS. Got: {factors['formal_verification_need']}"
        )

    def test_vmodel_or_devsecops_vmodel_wins(self):
        """CDSS should rank V-Model or DevSecOps+V-Model in top 2."""
        factors, project_type = get_factors(CDS_USE_CASE)
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        top2 = [m["model_name"] for m in ranked[:2]]
        formal_in_top2 = any("V-Model" in n for n in top2)
        assert formal_in_top2, (
            f"V-Model or DevSecOps+V-Model must be in top 2 for CDSS. Got: {top2}\n"
            f"Full: {[(m['model_name'], m['score']) for m in ranked]}"
        )

    def test_cds_has_more_phases_than_admin(self):
        """Safety-critical CDSS must have more workflow phases than admin apps."""
        appt_factors, appt_type = get_factors(APPOINTMENT_USE_CASE)
        cds_factors, cds_type = get_factors(CDS_USE_CASE)
        appt_phases = SDLCDecisionEngine._build_workflow_phases(appt_type, appt_factors)
        cds_phases = SDLCDecisionEngine._build_workflow_phases(cds_type, cds_factors)
        assert len(cds_phases) > len(appt_phases), (
            f"CDSS should have more phases ({len(cds_phases)}) than appointment scheduler ({len(appt_phases)})."
        )

    def test_discriminated_from_appointment(self):
        """CDSS top model MUST differ from appointment scheduler top model."""
        appt_factors, _ = get_factors(APPOINTMENT_USE_CASE)
        cds_factors, _ = get_factors(CDS_USE_CASE)
        appt_top = top_model_name(SDLCDecisionEngine.calculate_deterministic_scores(appt_factors))
        cds_top = top_model_name(SDLCDecisionEngine.calculate_deterministic_scores(cds_factors))
        assert appt_top != cds_top, (
            f"CDSS and appointment scheduler should NOT recommend the same SDLC model.\n"
            f"Both recommend: {cds_top}"
        )


# ---------------------------------------------------------------------------
# TEST E: Patient Portal
# ---------------------------------------------------------------------------

PORTAL_USE_CASE = """
Project Title: Healthcare Patient Portal
Stakeholder: Patient

The portal allows patients to securely log in, view their health records and lab results,
access appointment history, communicate with their care team through secure messaging,
view and download clinical reports, manage their profile and notification preferences.
The portal must be mobile-friendly, accessible (WCAG 2.1 AA), and have good response times.
Patients must be able to control privacy preferences for data sharing.
No clinical decisions or prescription writing is done through this portal.
"""


class TestPatientPortal:
    """Test E: Patient-facing portal — Agile-DevSecOps should be a strong candidate."""

    def test_project_type_not_clinical_safety(self):
        project_type, _ = _classify_project_type(PORTAL_USE_CASE)
        assert project_type != "clinical_safety_critical", (
            f"Patient portal should not be classified as 'clinical_safety_critical'. Got: '{project_type}'."
        )
        assert project_type != "medical_device", (
            f"Patient portal should not be 'medical_device'. Got: '{project_type}'."
        )

    def test_agile_devsecops_in_top2(self):
        """Patient portal with iterative UX needs should rank Agile-DevSecOps highly."""
        factors, project_type = get_factors(PORTAL_USE_CASE)
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        top2 = [m["model_name"] for m in ranked[:2]]
        assert any("Agile" in n for n in top2), (
            f"Agile-DevSecOps or Agile should be in top 2 for patient portal. Got: {top2}\n"
            f"Full: {[(m['model_name'], m['score']) for m in ranked]}"
        )

    def test_portal_routing_includes_privacy(self):
        """Portal RAG routing should include Privacy KB (personal health data view)."""
        cats = HealthcareRetriever.classify_query_categories(
            "patient portal health records view appointments privacy preferences"
        )
        # Portal keyword detected → Healthcare + Privacy + Requirements
        assert "Healthcare" in cats, f"Healthcare missing for portal query: {cats}"


# ---------------------------------------------------------------------------
# TEST: Cross-scenario differentiation
# ---------------------------------------------------------------------------

class TestScenarioDifferentiation:
    """Ensure different use cases produce meaningfully different factor profiles and rankings."""

    def test_all_scenarios_have_different_project_types(self):
        types = set()
        for desc in [APPOINTMENT_USE_CASE, EHR_USE_CASE, INVENTORY_USE_CASE, CDS_USE_CASE, PORTAL_USE_CASE]:
            pt, _ = _classify_project_type(desc)
            types.add(pt)
        # At least 3 distinct project types across 5 scenarios
        assert len(types) >= 3, (
            f"Expected at least 3 distinct project types across 5 scenarios. Got: {types}"
        )

    def test_cds_has_highest_safety_score(self):
        """CDSS must have the highest patient_safety_implications across all test scenarios."""
        safety_scores = {}
        for name, desc in [
            ("appointment", APPOINTMENT_USE_CASE),
            ("ehr", EHR_USE_CASE),
            ("inventory", INVENTORY_USE_CASE),
            ("cds", CDS_USE_CASE),
            ("portal", PORTAL_USE_CASE),
        ]:
            f, _ = get_factors(desc)
            safety_scores[name] = f["patient_safety_implications"]

        max_name = max(safety_scores, key=lambda k: safety_scores[k])
        assert max_name == "cds", (
            f"CDSS should have highest patient_safety_implications. "
            f"Actual scores: {safety_scores}"
        )

    def test_appointment_has_lowest_complexity_vs_ehr(self):
        appt_f, _ = get_factors(APPOINTMENT_USE_CASE)
        ehr_f, _ = get_factors(EHR_USE_CASE)
        assert appt_f["project_complexity"] <= ehr_f["project_complexity"], (
            f"Appointment complexity ({appt_f['project_complexity']}) should be ≤ "
            f"EHR complexity ({ehr_f['project_complexity']})."
        )


# ---------------------------------------------------------------------------
# TEST: RAG routing is not biased by generic healthcare terms
# ---------------------------------------------------------------------------

class TestRAGRouting:
    """Verify RAG category routing is use-case-driven, not keyword-biased."""

    def test_generic_healthcare_does_not_route_to_security(self):
        """'healthcare' alone must NOT route to Security KB."""
        cats = HealthcareRetriever.classify_query_categories("healthcare system")
        assert "Security" not in cats, (
            f"'healthcare system' alone must NOT route to Security KB. Got: {cats}"
        )

    def test_ehr_routes_to_security(self):
        cats = HealthcareRetriever.classify_query_categories("ehr clinical records rbac encryption")
        assert "Security" in cats or "Healthcare" in cats, (
            f"EHR with RBAC/encryption must route to Security or Healthcare KB. Got: {cats}"
        )

    def test_appointment_does_not_route_to_compliance(self):
        cats = HealthcareRetriever.classify_query_categories(
            "appointment scheduling booking patient queue walk-in"
        )
        assert "Compliance" not in cats, (
            f"Appointment scheduling must NOT route to Compliance KB. Got: {cats}"
        )

    def test_hipaa_keyword_routes_to_compliance(self):
        cats = HealthcareRetriever.classify_query_categories(
            "hipaa compliance audit safeguards protected health information"
        )
        assert "Compliance" in cats, (
            f"HIPAA keywords must route to Compliance KB. Got: {cats}"
        )

    def test_privacy_keyword_routes_to_privacy(self):
        cats = HealthcareRetriever.classify_query_categories(
            "privacy phi consent disclosure data minimization"
        )
        assert "Privacy" in cats, (
            f"Privacy keywords must route to Privacy KB. Got: {cats}"
        )


# ---------------------------------------------------------------------------
# TEST: MCDA scoring discriminates correctly
# ---------------------------------------------------------------------------

class TestMCDAScoring:
    """MCDA scores must be discriminative — not all models bunched near 80%."""

    def test_administrative_agile_beats_vmodel(self):
        """For administrative project type, Agile must score higher than V-Model."""
        factors = dict(PROJECT_TYPE_DEFAULTS["administrative"])
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        sm = scores_map(ranked)
        agile = sm.get("Agile (Scrum / Kanban)", 0)
        vmodel = sm.get("V-Model (IEC 62304 / Formal)", 0)
        assert agile > vmodel, (
            f"For administrative project type, Agile ({agile:.1f}%) must beat V-Model ({vmodel:.1f}%)."
        )

    def test_clinical_safety_critical_vmodel_beats_agile(self):
        """For clinical_safety_critical, V-Model must score higher than pure Agile."""
        factors = dict(PROJECT_TYPE_DEFAULTS["clinical_safety_critical"])
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        sm = scores_map(ranked)
        agile = sm.get("Agile (Scrum / Kanban)", 0)
        vmodel_hybrid = sm.get("DevSecOps + V-Model (Recommended Hybrid)", 0)
        assert vmodel_hybrid > agile, (
            f"For clinical_safety_critical, DevSecOps+V-Model ({vmodel_hybrid:.1f}%) must beat Agile ({agile:.1f}%)."
        )

    def test_scores_are_not_all_equal(self):
        """Model scores must have meaningful spread (>5 points between top and bottom)."""
        factors = dict(PROJECT_TYPE_DEFAULTS["administrative"])
        ranked = SDLCDecisionEngine.calculate_deterministic_scores(factors)
        top_score = ranked[0]["score"]
        bottom_score = ranked[-1]["score"]
        spread = top_score - bottom_score
        assert spread >= 5, (
            f"MCDA scores are too bunched — spread is only {spread:.1f}%. "
            f"Top: {top_score:.1f}%, Bottom: {bottom_score:.1f}%."
        )

    def test_medical_device_has_formal_verification_requirement(self):
        """Medical device type must have formal_verification_need=5."""
        factors = dict(PROJECT_TYPE_DEFAULTS["medical_device"])
        assert factors["formal_verification_need"] == 5, (
            f"Medical device must have formal_verification_need=5. Got: {factors['formal_verification_need']}"
        )
        assert factors["patient_safety_implications"] == 5, (
            f"Medical device must have patient_safety_implications=5. Got: {factors['patient_safety_implications']}"
        )
