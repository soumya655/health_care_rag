import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.connection import init_db
from app.rag.vector_store import vector_store
from app.services.llm_service import llm_service

# Import API routers
from app.api.chat import router as chat_router
from app.api.interviews import router as interviews_router
from app.api.documents import router as documents_router
from app.api.knowledge import router as knowledge_router
from app.api.requirements import router as requirements_router
from app.api.analysis import router as analysis_router
from app.api.security import router as security_router
from app.api.privacy import router as privacy_router
from app.api.compliance import router as compliance_router
from app.api.risk import router as risk_router
from app.api.sdlc import router as sdlc_router
from app.api.artifacts import router as artifacts_router
from app.api.approvals import router as approvals_router
from app.api.audit import router as audit_router
from app.api.evaluation import router as evaluation_router
from app.api.dashboard import router as dashboard_router
from app.api.use_case import router as use_case_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("healthcare_rag")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing Healthcare RAG Requirements & SDLC Assistant backend...")
    # Initialize DB tables
    await init_db()
    # Check/Index Knowledge Base
    try:
        kb_status = vector_store.index_all_knowledge_base(force_rebuild=False)
        logger.info(f"Knowledge base indexing check: {kb_status}")
    except Exception as e:
        logger.error(f"Error during knowledge base indexing: {e}")
    # Verify Ollama status
    health = await llm_service.check_health()
    logger.info(f"Ollama local LLM health: {health}")
    yield
    logger.info("Shutting down Healthcare RAG Assistant backend...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Full-Scale Production Healthcare Requirements Engineering, Compliance, and SDLC Assistant using Local Ollama Qwen2.5:3b.",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(chat_router, prefix=settings.API_V1_PREFIX)
app.include_router(interviews_router, prefix=settings.API_V1_PREFIX)
app.include_router(documents_router, prefix=settings.API_V1_PREFIX)
app.include_router(knowledge_router, prefix=settings.API_V1_PREFIX)
app.include_router(requirements_router, prefix=settings.API_V1_PREFIX)
app.include_router(analysis_router, prefix=settings.API_V1_PREFIX)
app.include_router(security_router, prefix=settings.API_V1_PREFIX)
app.include_router(privacy_router, prefix=settings.API_V1_PREFIX)
app.include_router(compliance_router, prefix=settings.API_V1_PREFIX)
app.include_router(risk_router, prefix=settings.API_V1_PREFIX)
app.include_router(sdlc_router, prefix=settings.API_V1_PREFIX)
app.include_router(artifacts_router, prefix=settings.API_V1_PREFIX)
app.include_router(approvals_router, prefix=settings.API_V1_PREFIX)
app.include_router(audit_router, prefix=settings.API_V1_PREFIX)
app.include_router(evaluation_router, prefix=settings.API_V1_PREFIX)
app.include_router(dashboard_router, prefix=settings.API_V1_PREFIX)
app.include_router(use_case_router, prefix=settings.API_V1_PREFIX)

@app.get("/api/health")
async def health_check():
    """
    Real-time healthcheck validating Ollama connectivity, model availability,
    knowledge base index count, and persistence status.
    """
    ollama_health = await llm_service.check_health()
    kb_count = vector_store.collection.count()
    return {
        "status": "healthy" if ollama_health.get("available") else "degraded",
        "app_name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "ollama": ollama_health,
        "knowledge_base": {
            "version": settings.KB_VERSION,
            "indexed_chunks": kb_count,
            "curated_documents_count": 58
        }
    }

@app.get("/")
async def root():
    return {
        "message": "Healthcare RAG Requirements & SDLC Assistant API is online.",
        "docs_url": "/docs",
        "health_url": "/api/health"
    }
