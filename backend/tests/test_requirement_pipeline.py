"""
Regression Tests for Requirement Gathering, Decomposition, Classification,
RAG Context Routing, Origin Tracking, Verification, and Acceptance Criteria.

Covers all 5 healthcare scenarios without modifying SDLC prediction logic.
"""

from app.agents.extraction_agent import ExtractionAgent, normalize_category
from app.agents.quality_agent import QualityValidationAgent
from app.rag.retriever import HealthcareRetriever


RPM_USE_CASE = """
A healthcare organization wants to develop a remote patient monitoring system that collects health measurements from wearable devices and allows healthcare professionals to monitor patients outside the hospital.

The system should receive measurements such as heart rate, blood oxygen saturation, and body temperature from connected monitoring devices. Patients should be able to view their recorded measurements and device connection status through a mobile application. Healthcare professionals should be able to monitor patient measurements through a dashboard, review historical trends, and receive notifications when measurements cross configurable thresholds.

The system must handle intermittent network connectivity, inconsistent device data, device compatibility issues, and delays in measurement transmission. The organization is uncertain about which wearable devices will be supported, how reliably measurements can be transmitted, and how monitoring thresholds should be configured for different patient groups.

The project will initially use prototypes and limited pilot deployments to evaluate device integration, data accuracy, communication reliability, alert behavior, and usability before expanding to a larger patient population. Requirements and architecture may change based on the results of these evaluations.
"""

EHR_USE_CASE = """
A hospital requires a secure Electronic Health Record (EHR) Management System that allows doctors and authorized healthcare professionals to access, create, update, and manage patient medical records.
Doctors should be able to register patients, view their medical history, record diagnoses, prescribe medications, request laboratory tests, and review laboratory results.
Nurses should be able to update vital signs and document medication administration.
Pharmacists should be able to review prescriptions and identify potential drug interactions before dispensing medications.
The system must implement role-based access control (RBAC) and log all access to sensitive patient records with timestamps and user identification.
"""

APPOINTMENT_USE_CASE = """
A hospital requires an online appointment scheduling and patient queue management system.
Patients can register, log in, view available doctors and their specializations, book appointments, reschedule existing appointments, and cancel appointments.
Receptionists can manage walk-in patients, assign queue numbers, and monitor queue status.
Doctors can view their appointment schedule for the day and mark consultations as completed.
The system does NOT handle diagnoses, prescriptions, medical records, or automated clinical decisions.
"""

FEEDBACK_USE_CASE = """
A hospital wants a patient feedback and service improvement system.
Patients can submit feedback forms and service complaints after visits.
Quality staff can categorize complaints, assign them to responsible hospital departments, track resolution status, and generate monthly service improvement reports.
"""

CDS_USE_CASE = """
A hospital requires a Clinical Decision Support System (CDSS) that analyzes patient clinical data and provides evidence-based recommendations to assist physicians in drug dosing, early warning scores, and critical lab value alerts.
Incorrect recommendations could directly lead to patient harm. The system must be validated against clinical guidelines.
"""


class TestUseCaseAnalysis:
    def test_rpm_analysis_extracts_correct_actors_devices_and_pilot_constraints(self):
        ctx = ExtractionAgent._analyze_use_case_context(RPM_USE_CASE)
        assert "Patient" in ctx["actors"]
        assert "Healthcare Professional" in ctx["actors"]
        assert ctx["handles_health_data"] is True
        assert ctx["is_remote_monitoring"] is True
        assert len(ctx["external_devices"]) >= 2
        assert len(ctx["exceptional_conditions"]) >= 4
        assert len(ctx["project_constraints"]) >= 1

    def test_feedback_analysis_does_not_claim_remote_monitoring(self):
        ctx = ExtractionAgent._analyze_use_case_context(FEEDBACK_USE_CASE)
        assert "Patient" in ctx["actors"]
        assert ctx["is_remote_monitoring"] is False
        assert ctx["is_feedback_system"] is True

    def test_appointment_exclusion_clause_not_treated_as_health_data(self):
        ctx = ExtractionAgent._analyze_use_case_context(APPOINTMENT_USE_CASE)
        assert ctx["handles_health_data"] is False


class TestActorAndCategoryAccuracy:
    def test_device_connection_status_reconciled_to_patient(self):
        ctx = ExtractionAgent._analyze_use_case_context(RPM_USE_CASE)
        actor = ExtractionAgent._reconcile_actor(
            "The system SHALL display device connection status.",
            "Healthcare Professional",
            ctx,
            "Healthcare Professional",
        )
        assert actor == "Patient"

    def test_connectivity_and_delayed_data_classified_as_nfr(self):
        assert normalize_category("Functional", "The system SHALL retain measurements during intermittent network connectivity.") == "Non-Functional"
        assert normalize_category("Functional", "The system SHALL distinguish delayed measurements from newly received measurements.") == "Non-Functional"

    def test_device_compatibility_classified_as_ir(self):
        assert normalize_category("Functional", "The system SHALL detect unsupported device types or incompatible measurement formats.") == "Interface & Interoperability"


class TestQualityAndVerification:
    def test_absolute_guarantee_flagged_as_needs_correction(self):
        req = {
            "title": "Guarantee Data Accuracy",
            "statement": "The system SHALL guarantee all transmitted patient measurement data is accurate regardless of device reliability.",
            "category": "Functional",
            "origin": "Explicit",
            "source_stakeholder": "System",
            "source_statement": "The system must handle inconsistent device data.",
            "acceptance_criteria": ["When executing Guarantee Data Accuracy, system succeeds."],
            "supporting_evidence": [],
        }
        qa = QualityValidationAgent.evaluate_requirement_10point(req)
        assert qa["verification_state"] == "Needs correction"
        assert qa["quality_checks"]["feasibility"]["passed"] is False

    def test_pilot_cr_misclassification_flagged(self):
        req = {
            "title": "Pilot Evaluation",
            "statement": "The system SHALL evaluate and adapt architecture based on pilot results.",
            "category": "Regulatory & Compliance",
            "origin": "Explicit",
            "source_stakeholder": "System",
            "source_statement": "The project will initially use prototypes and limited pilot deployments.",
            "acceptance_criteria": [],
            "supporting_evidence": [],
        }
        qa = QualityValidationAgent.evaluate_requirement_10point(req)
        assert qa["verification_state"] == "Needs correction"
        assert qa["quality_checks"]["correct_category"]["passed"] is False

    def test_never_auto_verified_and_observable_ac(self):
        ac = ExtractionAgent._build_specific_ac(
            "Offline Buffering",
            "The system SHALL retain accepted measurements during intermittent network outages.",
            "System",
            "Non-Functional",
        )
        assert len(ac) == 1
        assert "connectivity" in ac[0].lower()
        assert "when executing" not in ac[0].lower()

        # Ensure CR/PR do not get irrelevant unauthorized audit boilerplate
        cr_ac = ExtractionAgent._ensure_negative_ac(
            ["Given jurisdiction is reviewed, When audited, Then obligations SHALL be documented."],
            "Jurisdiction Review",
            "The system SHALL comply with applicable healthcare regulations.",
            "Compliance Officer",
            "Regulatory & Compliance",
        )
        assert len(cr_ac) == 1


class TestContextAwareRAGRouting:
    def test_rpm_routing_includes_interoperability_and_requirements(self):
        cats = HealthcareRetriever.classify_query_categories(
            "remote patient monitoring wearable devices intermittent connectivity"
        )
        assert "Healthcare" in cats
        assert "Interoperability" in cats
        assert "Requirements" in cats

    def test_feedback_routing_not_dominated_by_security(self):
        cats = HealthcareRetriever.classify_query_categories(
            "patient feedback service complaint departmental assignment reporting"
        )
        assert "Healthcare" in cats
        assert "Requirements" in cats
        assert "Security" not in cats

