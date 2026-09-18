import pytest
import pytest_asyncio
import httpx
from app.main import app
from app.database.connection import init_db

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    await init_db()

@pytest.mark.asyncio
async def test_api_health():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "ollama" in data
        assert "knowledge_base" in data

@pytest.mark.asyncio
async def test_api_knowledge_overview():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/api/knowledge")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_files"] == 58
        assert data["total_categories"] == 8

@pytest.mark.asyncio
async def test_api_sdlc_recommendation():
    factors = {
        "project_name": "Emergency Medical Records System",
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
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/sdlc/recommend", json=factors)
        assert resp.status_code == 200
        data = resp.json()
        assert "ranked_models" in data
        assert len(data["ranked_models"]) == 6
        assert data["ranked_models"][0]["score"] > 80.0
        assert len(data["recommended_workflow_phases"]) >= 4

@pytest.mark.asyncio
async def test_api_dashboard_stats():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/api/dashboard/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_requirements" in data
        assert "knowledge_base_documents" in data
        assert data["knowledge_base_documents"] == 58
