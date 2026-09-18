import datetime
from sqlalchemy import (
    Column, String, Text, Integer, Float, Boolean, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database.connection import Base

def utcnow():
    return datetime.datetime.now(datetime.timezone.utc)

class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(String(64), primary_key=True, index=True) # e.g. REQ-001
    title = Column(String(255), nullable=False)
    statement = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False, default="Functional") # primary category
    categories = Column(Text, nullable=False, default="[]") # JSON list of multi-label categories
    source_stakeholder = Column(String(255), nullable=True)
    source_document = Column(String(255), nullable=True)
    business_justification = Column(Text, nullable=True)
    priority = Column(String(50), nullable=False, default="Medium") # Critical, High, Medium, Low
    dependencies = Column(Text, nullable=False, default="[]") # JSON list
    assumptions = Column(Text, nullable=False, default="[]") # JSON list
    acceptance_criteria = Column(Text, nullable=False, default="[]") # JSON list
    applicable_regulations = Column(Text, nullable=False, default="[]") # JSON list
    security_controls = Column(Text, nullable=False, default="[]") # JSON list
    privacy_controls = Column(Text, nullable=False, default="[]") # JSON list
    risks = Column(Text, nullable=False, default="[]") # JSON list
    confidence = Column(Float, nullable=False, default=0.85)
    approval_status = Column(
        String(50), nullable=False, default="Draft"
    ) # Draft, Needs Clarification, Under Analysis, Under Review, Approved, Rejected, Baseline
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    versions = relationship("RequirementVersion", back_populates="requirement", cascade="all, delete-orphan")
    security_findings = relationship("SecurityFinding", back_populates="requirement", cascade="all, delete-orphan")
    privacy_findings = relationship("PrivacyFinding", back_populates="requirement", cascade="all, delete-orphan")
    compliance_mappings = relationship("ComplianceMapping", back_populates="requirement", cascade="all, delete-orphan")
    risk_items = relationship("RiskItem", back_populates="requirement", cascade="all, delete-orphan")

class RequirementVersion(Base):
    __tablename__ = "requirement_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    requirement_id = Column(String(64), ForeignKey("requirements.id", ondelete="CASCADE"), nullable=False)
    version_number = Column(Integer, nullable=False, default=1)
    changes_summary = Column(Text, nullable=True)
    snapshot_json = Column(Text, nullable=False) # Full JSON dump of requirement at this version
    updated_by = Column(String(100), default="System Agent")
    timestamp = Column(DateTime(timezone=True), default=utcnow)

    requirement = relationship("Requirement", back_populates="versions")

class RequirementRelationship(Base):
    __tablename__ = "requirement_relationships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_req_id = Column(String(64), ForeignKey("requirements.id", ondelete="CASCADE"), nullable=False, index=True)
    target_req_id = Column(String(64), nullable=False, index=True)
    relationship_type = Column(String(50), nullable=False) # depends_on, conflicts_with, implements, verifies
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

class StakeholderInterview(Base):
    __tablename__ = "stakeholder_interviews"

    id = Column(String(64), primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    stakeholder_role = Column(String(100), nullable=False, default="Doctor")
    clinical_domain = Column(String(100), nullable=True)
    status = Column(String(50), nullable=False, default="Active") # Active, Completed, Paused
    summary = Column(Text, nullable=True)
    extracted_req_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    messages = relationship("InterviewMessage", back_populates="interview", cascade="all, delete-orphan")

class InterviewMessage(Base):
    __tablename__ = "interview_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(String(64), ForeignKey("stakeholder_interviews.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False) # user or assistant
    content = Column(Text, nullable=False)
    dimensions_explored = Column(Text, default="[]") # JSON list of explored SDLC/healthcare dimensions
    follow_up_needed = Column(Boolean, default=False)
    suggested_follow_ups = Column(Text, default="[]") # JSON list
    timestamp = Column(DateTime(timezone=True), default=utcnow)

    interview = relationship("StakeholderInterview", back_populates="messages")

class Document(Base):
    __tablename__ = "documents"

    id = Column(String(64), primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False) # pdf, docx, txt, md
    file_path = Column(String(512), nullable=False)
    file_size = Column(Integer, nullable=False)
    document_category = Column(String(50), nullable=False, default="Uploaded") # Uploaded, CuratedKB, SRS, Policy
    is_indexed = Column(Boolean, default=False)
    srs_section_detected = Column(Boolean, default=False)
    metadata_json = Column(Text, default="{}")
    raw_content = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(String(64), primary_key=True)
    document_id = Column(String(64), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column(Text, default="{}")
    srs_heading_hierarchy = Column(String(255), nullable=True)

    document = relationship("Document", back_populates="chunks")

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    target_type = Column(String(50), nullable=False) # Requirement, Prompt, Document
    target_id = Column(String(64), nullable=False, index=True)
    overall_quality_score = Column(Float, default=0.0)
    ambiguity_findings = Column(Text, default="[]") # JSON list
    incompleteness_findings = Column(Text, default="[]") # JSON list
    inconsistency_findings = Column(Text, default="[]") # JSON list
    conflict_findings = Column(Text, default="[]") # JSON list
    recommendations = Column(Text, default="[]") # JSON list
    clarification_questions = Column(Text, default="[]") # JSON list
    timestamp = Column(DateTime(timezone=True), default=utcnow)

class SecurityFinding(Base):
    __tablename__ = "security_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    requirement_id = Column(String(64), ForeignKey("requirements.id", ondelete="CASCADE"), nullable=False, index=True)
    finding_type = Column(String(100), nullable=False) # Missing MFA, Unrestricted Access, Missing Audit
    severity = Column(String(50), nullable=False, default="Medium") # Critical, High, Medium, Low
    description = Column(Text, nullable=False)
    affected_components = Column(Text, default="[]")
    recommended_controls = Column(Text, default="[]")
    timestamp = Column(DateTime(timezone=True), default=utcnow)

    requirement = relationship("Requirement", back_populates="security_findings")

class PrivacyFinding(Base):
    __tablename__ = "privacy_findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    requirement_id = Column(String(64), ForeignKey("requirements.id", ondelete="CASCADE"), nullable=False, index=True)
    finding_type = Column(String(100), nullable=False) # PHI Exposure, Missing Consent, Over-retention
    severity = Column(String(50), nullable=False, default="Medium")
    description = Column(Text, nullable=False)
    affected_phi_categories = Column(Text, default="[]") # Names, MRNs, Diagnoses, etc.
    recommended_safeguards = Column(Text, default="[]")
    timestamp = Column(DateTime(timezone=True), default=utcnow)

    requirement = relationship("Requirement", back_populates="privacy_findings")

class ComplianceMapping(Base):
    __tablename__ = "compliance_mappings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    requirement_id = Column(String(64), ForeignKey("requirements.id", ondelete="CASCADE"), nullable=False, index=True)
    regulation = Column(String(100), nullable=False) # HIPAA, HITECH, FDA SaMD, GDPR
    section = Column(String(100), nullable=False) # 45 CFR § 164.312(a)(1)
    control_title = Column(String(255), nullable=False)
    compliance_status = Column(String(50), nullable=False, default="Compliant") # Compliant, Partial, Gap
    gap_description = Column(Text, nullable=True)
    human_approval_required = Column(Boolean, default=False)
    timestamp = Column(DateTime(timezone=True), default=utcnow)

    requirement = relationship("Requirement", back_populates="compliance_mappings")

class RiskItem(Base):
    __tablename__ = "risk_items"

    id = Column(String(64), primary_key=True, index=True) # RSK-001
    requirement_id = Column(String(64), ForeignKey("requirements.id", ondelete="SET NULL"), nullable=True, index=True)
    category = Column(String(100), nullable=False) # Patient Safety, Privacy, Cyber, etc.
    description = Column(Text, nullable=False)
    likelihood = Column(Integer, nullable=False, default=3) # 1-5
    impact = Column(Integer, nullable=False, default=3) # 1-5
    severity = Column(Integer, nullable=False, default=9) # 1-25
    mitigation = Column(Text, nullable=False)
    owner = Column(String(100), default="Clinical Safety Officer")
    status = Column(String(50), default="Open") # Open, Mitigated, Accepted, Closed
    timestamp = Column(DateTime(timezone=True), default=utcnow)

    requirement = relationship("Requirement", back_populates="risk_items")

class SDLCRecommendation(Base):
    __tablename__ = "sdlc_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_name = Column(String(255), nullable=False)
    derived_factors = Column(Text, nullable=False) # JSON dictionary of derived factors
    ranked_models = Column(Text, nullable=False) # JSON array: [{"model": "...", "score": 88.5, ...}]
    recommended_model = Column(String(100), nullable=False)
    rationale = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

class SDLCWorkflow(Base):
    __tablename__ = "sdlc_workflows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sdlc_recommendation_id = Column(Integer, ForeignKey("sdlc_recommendations.id", ondelete="CASCADE"), nullable=True)
    model_name = Column(String(100), nullable=False)
    phases_json = Column(Text, nullable=False) # JSON array of workflow phases, activities, gates
    gates_json = Column(Text, nullable=False) # JSON array of human approval gates
    created_at = Column(DateTime(timezone=True), default=utcnow)

class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(String(64), primary_key=True, index=True) # ART-SRS-001
    artifact_type = Column(String(50), nullable=False) # SRS, UserStories, UseCases, AcceptanceCriteria, RiskRegister, TraceabilityMatrix
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    version = Column(String(20), default="1.0")
    created_at = Column(DateTime(timezone=True), default=utcnow)

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(String(64), primary_key=True, index=True) # APP-001
    entity_type = Column(String(50), nullable=False) # Requirement, RegulationMapping, SDLCRecommendation, Artifact
    entity_id = Column(String(64), nullable=False)
    title = Column(String(255), nullable=False)
    request_type = Column(String(50), nullable=False, default="Baseline Approval")
    status = Column(String(50), nullable=False, default="Pending") # Pending, Approved, Rejected, ClarificationRequested
    review_notes = Column(Text, nullable=True)
    reviewer_id = Column(String(100), nullable=True)
    requested_at = Column(DateTime(timezone=True), default=utcnow)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String(100), nullable=False, index=True) # USER_PROMPT, MODEL_RESPONSE, REQ_EXTRACTED, APPROVAL, etc.
    user_id = Column(String(100), default="Current User")
    action = Column(String(100), nullable=False)
    target_entity = Column(String(100), nullable=True)
    target_id = Column(String(100), nullable=True)
    details_json = Column(Text, default="{}")
    model_version = Column(String(50), nullable=True)
    kb_version = Column(String(50), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow, index=True)

class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id = Column(String(64), primary_key=True, index=True) # EVAL-20240907-001
    suite_name = Column(String(255), nullable=False)
    test_cases_count = Column(Integer, default=0)
    metrics_json = Column(Text, default="{}")
    results_json = Column(Text, default="[]")
    executed_at = Column(DateTime(timezone=True), default=utcnow)
