import pytest
import pytest_asyncio
import httpx
from app.main import app
from app.database.connection import init_db


EHR_REGRESSION_USE_CASE = """A hospital requires a secure Electronic Health Record (EHR) Management System that allows doctors and authorized healthcare professionals to access, create, update, and manage patient medical records.

Doctors should be able to register patients, view their medical history, record diagnoses, prescribe medications, request laboratory tests, and review laboratory results.

Nurses should be able to update vital signs, monitor patient status, and document medication administration.

Pharmacists should be able to review prescriptions and identify potential drug interactions before dispensing medications.

Patients should have access to a secure portal where they can view their medical history, prescriptions, laboratory reports, and upcoming appointments.

The system must implement role-based access control (RBAC), ensuring that users can only access information relevant to their responsibilities. All access to sensitive patient records must be logged with timestamps and user identification.

In emergency situations, authorized doctors should be able to use a break-glass override to access restricted patient information. Every emergency access must require justification and generate an audit event for subsequent review.

The system must protect patient information through encryption, secure authentication, session management, and access monitoring. Patient consent and privacy preferences must be respected when sharing medical information.

The system should also support audit trails, automatic session timeouts, data backup, and recovery mechanisms. It must maintain confidentiality, integrity, availability, usability, and compliance with applicable healthcare data protection requirements."""


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    await init_db()


@pytest.mark.asyncio
async def test_ehr_regression_atomic_decomposition_and_proceed():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
        timeout=240.0,
    ) as client:
        # 1. Analyze multi-paragraph EHR scenario
        analyze_resp = await client.post(
            "/api/use-case/analyze",
            json={
                "project_title": "Secure Healthcare Electronic Health Record (EHR) Management System",
                "use_case": EHR_REGRESSION_USE_CASE,
                "stakeholder_role": "Doctor",
            },
        )
        assert analyze_resp.status_code == 200
        analyzed = analyze_resp.json()
        reqs = analyzed["requirements"]

        # Must NOT collapse into 1 requirement
        assert len(reqs) >= 12, f"Expected atomic decomposition (>=12 reqs), got {len(reqs)}"

        # Unique IDs & no entire paragraph statements
        ids = [r["id"] for r in reqs]
        assert len(ids) == len(set(ids)), f"Duplicate IDs found: {ids}"
        for r in reqs:
            assert len(r["statement"]) < 360, f"Statement too long / collapsed: {r['statement']}"
            assert r["verification_status"] == "Pending"
            assert r["source_statement"]
            assert len(r["acceptance_criteria"]) >= 1
            assert "when performing action, then system succeeds" not in " ".join(r["acceptance_criteria"]).lower()
            assert "supporting_evidence" in r

        # Must cover multiple canonical categories (FR + Security + at least Privacy/NFR/Compliance)
        cats = {r["category"] for r in reqs}
        assert "Functional" in cats
        assert "Security" in cats
        assert len(cats) >= 3

        # 2. Unverified requirements MUST be rejected by /proceed
        unverified_resp = await client.post(
            "/api/use-case/proceed",
            json={
                "project_title": analyzed["project_title"],
                "use_case": EHR_REGRESSION_USE_CASE,
                "stakeholder_role": "Doctor",
                "verified_requirements": reqs,  # still Pending!
                "citations": analyzed["citations"],
            },
        )
        assert unverified_resp.status_code == 400

        # 3. Verify requirements (and edit one title to check persistence) and proceed
        verified_reqs = []
        for idx, r in enumerate(reqs):
            rc = dict(r)
            rc["verification_status"] = "Verified"
            rc["included"] = True
            if idx == 0:
                rc["reviewer_notes"] = "Verified by regression suite"
            verified_reqs.append(rc)

        proceed_resp = await client.post(
            "/api/use-case/proceed",
            json={
                "project_title": analyzed["project_title"],
                "use_case": EHR_REGRESSION_USE_CASE,
                "stakeholder_role": "Doctor",
                "verified_requirements": verified_reqs,
                "citations": analyzed["citations"],
                "risks": analyzed.get("risk_analysis", {}).get("identified_risks", []),
                "reviewer_notes": "Regression verification sign-off",
            },
        )
        assert proceed_resp.status_code == 200
        proceeded = proceed_resp.json()
        assert proceeded["verified_count"] == len(verified_reqs)

        srs = proceeded["srs_artifact"]["content"]
        assert "1. Introduction" in srs
        assert "2. Overall Description" in srs
        assert "3. Specific System Features" in srs
        assert "5.2 Security Requirements" in srs
        assert "Appendix B: Requirements Traceability Matrix" in srs
        # SRS must contain decomposed requirement IDs
        assert proceeded["saved_requirement_ids"][0] in srs

        # SDLC prediction continues working
        assert proceeded["sdlc_prediction"]["recommended_model"]
        assert len(proceeded["sdlc_prediction"]["ranked_models"]) == 6


@pytest.mark.asyncio
async def test_short_use_case_stays_concise():
    short_uc = "Nurses shall record patient vital signs during inpatient rounds."
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
        timeout=120.0,
    ) as client:
        resp = await client.post(
            "/api/use-case/analyze",
            json={
                "project_title": "Vital Signs Recording",
                "use_case": short_uc,
                "stakeholder_role": "Nurse",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        reqs = data["requirements"]
        assert 1 <= len(reqs) <= 6, f"Short use case bloated to {len(reqs)} requirements"
