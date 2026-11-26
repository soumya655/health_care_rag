import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# =============================================================================
# CHAT SCHEMAS
# =============================================================================
class ChatMessage(BaseModel):
    role: str # "user" | "assistant" | "system"
    content: str

class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="Natural language prompt")
    conversation_id: Optional[str] = None
    stakeholder_role: Optional[str] = "Doctor"
    include_analysis: bool = True
    context_filters: Optional[Dict[str, Any]] = None
    conversation_history: Optional[List[ChatMessage]] = None

class Citation(BaseModel):
    title: str
    category: str
    source: str
    jurisdiction: str
    file_path: str
    snippet: str
    similarity_score: float

class ConfidenceBreakdown(BaseModel):
    overall_confidence: float # 0.0 to 1.0
    evidence_coverage: float # 0.0 to 1.0
    retrieval_relevance: float # 0.0 to 1.0
    contradiction_score: float # 0.0 to 1.0
    is_sufficient_evidence: bool
    confidence_level: str # High, Moderate, Low, Insufficient

class ChatResponse(BaseModel):
    response: str
    task_classification: str # Requirement Elicitation, Security Analysis, SDLC Query, Compliance Check, etc.
    intent: str = "casual_conversation"
    mode: str = "conversational"
    display_badge: str = "Local Qwen · Conversational"
    use_rag: bool = False
    extracted_requirements: List[Dict[str, Any]] = []
    citations: List[Citation] = []
    confidence: Optional[ConfidenceBreakdown] = None
    clarification_questions: List[str] = []
    warnings: List[str] = []
    suggested_follow_ups: List[str] = []
    model_version: str
    kb_version: str

# =============================================================================
# REQUIREMENT SCHEMAS
# =============================================================================
class RequirementBase(BaseModel):
    title: str
    statement: str
    description: Optional[str] = None
    category: str = "Functional"
    categories: List[str] = ["Functional"]
    source_stakeholder: Optional[str] = None
    source_document: Optional[str] = None
    business_justification: Optional[str] = None
    priority: str = "Medium" # Critical, High, Medium, Low
    dependencies: List[str] = []
    assumptions: List[str] = []
    acceptance_criteria: List[str] = []
    applicable_regulations: List[str] = []
    security_controls: List[str] = []
    privacy_controls: List[str] = []
    risks: List[str] = []
    confidence: float = 0.85
    approval_status: str = "Draft"

class RequirementCreate(RequirementBase):
    id: Optional[str] = None

class RequirementUpdate(BaseModel):
    title: Optional[str] = None
    statement: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    categories: Optional[List[str]] = None
    priority: Optional[str] = None
    business_justification: Optional[str] = None
    dependencies: Optional[List[str]] = None
    assumptions: Optional[List[str]] = None
    acceptance_criteria: Optional[List[str]] = None
    applicable_regulations: Optional[List[str]] = None
    security_controls: Optional[List[str]] = None
    privacy_controls: Optional[List[str]] = None
    risks: Optional[List[str]] = None
    approval_status: Optional[str] = None
    confidence: Optional[float] = None
    change_summary: Optional[str] = "Manual user update"

class RequirementOut(RequirementBase):
    id: str
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True

# =============================================================================
# STAKEHOLDER INTERVIEW SCHEMAS
# =============================================================================
class InterviewStartRequest(BaseModel):
    title: str = "Healthcare Systems Requirements Elicitation"
    stakeholder_role: str = "Doctor"
    clinical_domain: str = "EHR & Clinical Workflow"
    initial_statement: Optional[str] = None

class InterviewRespondRequest(BaseModel):
    message: str

class InterviewMessageOut(BaseModel):
    id: int
    role: str
    content: str
    dimensions_explored: List[str] = []
    follow_up_needed: bool = False
    suggested_follow_ups: List[str] = []
    timestamp: datetime.datetime

    class Config:
        from_attributes = True

class InterviewOut(BaseModel):
    id: str
    title: str
    stakeholder_role: str
    clinical_domain: Optional[str] = None
    status: str
    summary: Optional[str] = None
    extracted_req_count: int = 0
    created_at: datetime.datetime
    updated_at: datetime.datetime
    messages: List[InterviewMessageOut] = []

    class Config:
        from_attributes = True

# =============================================================================
# DOCUMENT SCHEMAS
# =============================================================================
class DocumentOut(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: int
    document_category: str
    is_indexed: bool
    srs_section_detected: bool
    metadata_json: Dict[str, Any] = {}
    created_at: datetime.datetime

    class Config:
        from_attributes = True

# =============================================================================
# SDLC SCHEMAS
# =============================================================================
class SDLCFactorInput(BaseModel):
    project_name: str = "Healthcare Platform"
    requirement_stability: int = Field(2, ge=1, le=5)
    regulatory_criticality: int = Field(5, ge=1, le=5)
    patient_safety_implications: int = Field(5, ge=1, le=5)
    security_risk: int = Field(5, ge=1, le=5)
    project_complexity: int = Field(4, ge=1, le=5)
    system_size: int = Field(4, ge=1, le=5)
    legacy_dependence: int = Field(3, ge=1, le=5)
    expected_change_frequency: int = Field(4, ge=1, le=5)
    need_continuous_delivery: int = Field(4, ge=1, le=5)
    stakeholder_availability: int = Field(3, ge=1, le=5)
    testing_rigor: int = Field(5, ge=1, le=5)
    documentation_rigor: int = Field(5, ge=1, le=5)
    failure_consequences: int = Field(5, ge=1, le=5)
    formal_verification_need: int = Field(4, ge=1, le=5)

class RankedSDLCModel(BaseModel):
    model_name: str
    score: float # 0 to 100
    rank: int
    fit_assessment: str # Optimal, Strong Candidate, Secondary, Poor Fit
    pros: List[str]
    cons: List[str]

class SDLCRecommendationOut(BaseModel):
    project_name: str
    derived_factors: Dict[str, Any]
    ranked_models: List[RankedSDLCModel]
    recommended_model: str
    deterministic_rationale: str
    llm_explanation: str
    recommended_workflow_phases: List[Dict[str, Any]] = []
    project_type: Optional[str] = None
    sensitivity_analysis: Optional[Dict[str, str]] = None

# =============================================================================
# ARTIFACT & APPROVAL SCHEMAS
# =============================================================================
class ArtifactGenerateRequest(BaseModel):
    artifact_type: str # SRS, UserStories, UseCases, AcceptanceCriteria, RiskRegister, TraceabilityMatrix
    title: Optional[str] = None
    scope_description: Optional[str] = None
    requirement_ids: Optional[List[str]] = None

class ArtifactOut(BaseModel):
    id: str
    artifact_type: str
    title: str
    content: str
    version: str
    created_at: datetime.datetime

    class Config:
        from_attributes = True

class ApprovalActionRequest(BaseModel):
    reviewer_id: str = "Authorized Reviewer"
    review_notes: Optional[str] = None

class ApprovalModifyRequest(BaseModel):
    reviewer_id: str = "Authorized Reviewer"
    review_notes: str
    modified_data: Dict[str, Any]

class ApprovalOut(BaseModel):
    id: str
    entity_type: str
    entity_id: str
    title: str
    request_type: str
    status: str
    review_notes: Optional[str] = None
    reviewer_id: Optional[str] = None
    requested_at: datetime.datetime
    reviewed_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True

# =============================================================================
# AUDIT & EVALUATION SCHEMAS
# =============================================================================
class AuditEventOut(BaseModel):
    id: int
    event_type: str
    user_id: str
    action: str
    target_entity: Optional[str] = None
    target_id: Optional[str] = None
    details_json: Dict[str, Any] = {}
    model_version: Optional[str] = None
    kb_version: Optional[str] = None
    timestamp: datetime.datetime

    class Config:
        from_attributes = True

class EvaluationRunOut(BaseModel):
    id: str
    suite_name: str
    test_cases_count: int
    metrics: Dict[str, Any]
    results: List[Dict[str, Any]]
    executed_at: datetime.datetime

    class Config:
        from_attributes = True

# =============================================================================
# USE CASE ANALYZER -> VERIFICATION -> IEEE SRS -> SDLC PREDICTION SCHEMAS
# =============================================================================
class UseCaseAnalyzeRequest(BaseModel):
    use_case: str = Field(..., min_length=5, description="Use case description to analyze for requirements")
    project_title: Optional[str] = None
    stakeholder_role: str = "Doctor"
    domain_context: Optional[str] = "Healthcare"

class UseCaseAnalyzeResponse(BaseModel):
    project_title: str
    use_case: str
    stakeholder_role: str
    requirements: List[Dict[str, Any]] = []
    category_counts: Dict[str, int] = {}
    citations: List[Dict[str, Any]] = []
    evidence_text: str = ""
    confidence: Optional[ConfidenceBreakdown] = None
    security_analysis: Dict[str, Any] = {}
    compliance_analysis: Dict[str, Any] = {}
    risk_analysis: Dict[str, Any] = {}
    quality_analysis: Dict[str, Any] = {}
    conflict_analysis: Dict[str, Any] = {}
    use_case_analysis: Dict[str, Any] = {}
    coverage_analysis: Dict[str, Any] = {}
    model_version: str
    kb_version: str

class UseCaseProceedRequest(BaseModel):
    project_title: str
    use_case: str
    stakeholder_role: str = "Doctor"
    verified_requirements: List[Dict[str, Any]] = Field(..., min_length=1)
    citations: List[Dict[str, Any]] = []
    risks: List[Dict[str, Any]] = []
    reviewer_notes: Optional[str] = None

class UseCaseProceedResponse(BaseModel):
    verified_count: int
    saved_requirement_ids: List[str]
    srs_artifact: ArtifactOut
    sdlc_prediction: SDLCRecommendationOut
    model_version: str
    kb_version: str
