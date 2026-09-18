import pytest
import pytest_asyncio
import httpx
from app.main import app
from app.services.intent_router import intent_router
from app.database.connection import init_db

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    await init_db()

@pytest.mark.asyncio
async def test_intent_router_deterministic_rules():
    # Casual & Greetings
    assert (await intent_router.route("hello"))["intent"] == "casual_conversation"
    assert (await intent_router.route("hi"))["intent"] == "casual_conversation"
    assert (await intent_router.route("hey"))["intent"] == "casual_conversation"
    assert (await intent_router.route("how are you?"))["intent"] == "casual_conversation"
    assert (await intent_router.route("thanks!"))["intent"] == "casual_conversation"
    assert (await intent_router.route("okay"))["intent"] == "casual_conversation"
    assert (await intent_router.route("tell me a joke"))["intent"] == "casual_conversation"

    # Capability
    assert (await intent_router.route("what can you do?"))["intent"] == "capability_question"

    # General non-healthcare question
    assert (await intent_router.route("What is Python?"))["intent"] == "general_conversation"

    # Healthcare Knowledge
    assert (await intent_router.route("What is RBAC?"))["intent"] == "healthcare_knowledge"
    assert (await intent_router.route("Explain FHIR"))["intent"] == "healthcare_knowledge"

    # Requirement statement
    req_res = await intent_router.route("Doctors should only be able to access patient records for patients they are authorized to treat.")
    assert req_res["intent"] == "requirement_extraction"
    assert req_res["use_rag"] is True
    assert req_res["mode"] == "requirements_analysis"

    # Ambiguity / Quality
    ambig_res = await intent_router.route("Analyze this requirement for ambiguity: System should be fast.")
    assert ambig_res["intent"] == "requirement_analysis"
    assert ambig_res["mode"] == "quality_analysis"

    # SDLC
    sdlc_res = await intent_router.route("Which SDLC should we use for a highly regulated healthcare application with strict verification requirements?")
    assert sdlc_res["intent"] == "sdlc_analysis"
    assert sdlc_res["mode"] == "sdlc_analysis"

    # Security
    sec_res = await intent_router.route("What security requirements should an EHR have?")
    assert sec_res["intent"] == "security_analysis"
    assert sec_res["use_rag"] is True

@pytest.mark.asyncio
async def test_chat_api_casual_conversation():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/chat", json={"prompt": "hello", "stakeholder_role": "Doctor"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["intent"] == "casual_conversation"
        assert data["mode"] == "conversational"
        assert data["use_rag"] is False
        assert len(data["extracted_requirements"]) == 0
        assert len(data["citations"]) == 0
        assert "hello" in data["response"].lower() or "how" in data["response"].lower() or "help" in data["response"].lower()

@pytest.mark.asyncio
async def test_chat_api_healthcare_requirement():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        prompt = "Doctors should only be able to access patient records for patients they are authorized to treat."
        resp = await client.post("/api/chat", json={"prompt": prompt, "stakeholder_role": "Doctor"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["intent"] == "requirement_extraction"
        assert data["mode"] == "requirements_analysis"
        assert data["use_rag"] is True
        assert len(data["citations"]) > 0
        assert len(data["extracted_requirements"]) > 0
