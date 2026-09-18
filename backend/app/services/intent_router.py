import re
import logging
from typing import Dict, Any, List, Optional
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

INTENT_CONFIG: Dict[str, Dict[str, Any]] = {
    "casual_conversation": {
        "use_rag": False,
        "mode": "conversational",
        "display_badge": "Local Qwen · Conversational",
        "agents": []
    },
    "capability_question": {
        "use_rag": False,
        "mode": "conversational",
        "display_badge": "Local Qwen · Conversational",
        "agents": []
    },
    "general_conversation": {
        "use_rag": False,
        "mode": "conversational",
        "display_badge": "Local Qwen · Conversational",
        "agents": []
    },
    "healthcare_knowledge": {
        "use_rag": True,
        "mode": "grounded_rag",
        "display_badge": "Local Qwen · Grounded RAG",
        "agents": []
    },
    "requirement_extraction": {
        "use_rag": True,
        "mode": "requirements_analysis",
        "display_badge": "Local Qwen · Requirements Analysis",
        "agents": [
            "extraction_agent",
            "classification_agent",
            "security_agent",
            "privacy_agent",
            "compliance_agent",
            "risk_agent",
            "quality_agent"
        ]
    },
    "requirement_analysis": {
        "use_rag": True,
        "mode": "quality_analysis",
        "display_badge": "Local Qwen · Quality Analysis",
        "agents": ["quality_agent", "conflict_agent"]
    },
    "security_analysis": {
        "use_rag": True,
        "mode": "security_analysis",
        "display_badge": "Local Qwen · Security Analysis",
        "agents": ["security_agent"]
    },
    "privacy_analysis": {
        "use_rag": True,
        "mode": "privacy_analysis",
        "display_badge": "Local Qwen · Privacy Analysis",
        "agents": ["privacy_agent"]
    },
    "compliance_analysis": {
        "use_rag": True,
        "mode": "compliance_analysis",
        "display_badge": "Local Qwen · Compliance Analysis",
        "agents": ["compliance_agent"]
    },
    "risk_analysis": {
        "use_rag": True,
        "mode": "risk_analysis",
        "display_badge": "Local Qwen · Risk Analysis",
        "agents": ["risk_agent"]
    },
    "sdlc_analysis": {
        "use_rag": True,
        "mode": "sdlc_analysis",
        "display_badge": "Local Qwen · SDLC Analysis",
        "agents": ["sdlc_agent"]
    },
    "artifact_generation": {
        "use_rag": True,
        "mode": "artifact_generation",
        "display_badge": "Local Qwen · Artifact Generation",
        "agents": ["documentation_agent"]
    },
    "document_question": {
        "use_rag": True,
        "mode": "grounded_rag",
        "display_badge": "Local Qwen · Grounded RAG",
        "agents": []
    },
    "knowledge_base_question": {
        "use_rag": True,
        "mode": "grounded_rag",
        "display_badge": "Local Qwen · Grounded RAG",
        "agents": []
    }
}

# Regex patterns for fast, deterministic detection
GREETINGS_PATTERN = re.compile(
    r'^(hi|hello|hey|howdy|greetings|good\s+(morning|afternoon|evening|day)|yo|heya)[\s!.,?]*$',
    re.IGNORECASE
)
PLEASANTRIES_PATTERN = re.compile(
    r'^(how\s+are\s+you|how\s+are\s+things|how\s+is\s+it\s+going|how\'?s\s+it\s+going|what\'?s\s+up|how\s+do\s+you\s+do)[\s!.,?]*$',
    re.IGNORECASE
)
GRATITUDE_PATTERN = re.compile(
    r'^(thanks|thank\s+you|thx|many\s+thanks|appreciate\s+it|thank\s+you\s+so\s+much|ty)[\s!.,?]*$',
    re.IGNORECASE
)
ACKNOWLEDGEMENT_PATTERN = re.compile(
    r'^(ok|okay|cool|got\s+it|great|understood|sure|fine|sounds\s+good|all\s+right|alright)[\s!.,?]*$',
    re.IGNORECASE
)
JOKES_PATTERN = re.compile(
    r'\b(tell\s+me\s+a\s+joke|make\s+me\s+laugh|say\s+something\s+funny|know\s+any\s+jokes)\b',
    re.IGNORECASE
)
CAPABILITIES_PATTERN = re.compile(
    r'\b(what\s+can\s+you\s+do|what\s+are\s+your\s+(capabilities|features)|who\s+are\s+you|help\s+me\s+understand\s+what\s+you\s+do|what\s+do\s+you\s+do)\b',
    re.IGNORECASE
)

# Healthcare domain keywords
HEALTHCARE_KEYWORDS = {
    "ehr", "emr", "hipaa", "fhir", "dicom", "pacs", "patient", "doctor", "nurse",
    "hospital", "clinical", "clinician", "physician", "medical", "phr", "hie",
    "cpoe", "bcma", "samd", "rbac", "abac", "phi", "break-glass", "breakglass",
    "hl7", "cures act", "42 cfr", "iec 62304", "iso 14971", "nist sp 800-66",
    "hitech", "prescribing", "telehealth", "telemedicine", "lis", "specimen",
    "laboratory", "radiology", "triage", "inpatient", "ambulatory", "safe harbor",
    "de-identification", "minimum necessary", "consent", "audit logging", "atna"
}

class IntentRouter:
    """
    Intelligent multi-tier Intent Router.
    Routes user requests into normal conversational chat vs healthcare/RAG/agentic workflows.
    Avoids unnecessary RAG/LLM invocation when intent is obvious.
    """

    @classmethod
    def contains_healthcare_context(cls, text: str) -> bool:
        text_lower = text.lower()
        words = set(re.findall(r'\b[a-z0-9\-\.]+\b', text_lower))
        return bool(words.intersection(HEALTHCARE_KEYWORDS)) or any(k in text_lower for k in [
            "cures act", "42 cfr", "iec 62304", "iso 14971", "nist 800", "smart on fhir",
            "break-glass", "safe harbor", "patient portal", "medical record", "health data"
        ])

    @classmethod
    def match_deterministic_rules(cls, prompt: str, conversation_history: Optional[List[Dict[str, str]]] = None) -> Optional[str]:
        cleaned = prompt.strip()
        lower = cleaned.lower()

        # 1. Casual greetings & pleasantries
        if GREETINGS_PATTERN.match(cleaned):
            return "casual_conversation"
        if PLEASANTRIES_PATTERN.match(cleaned):
            return "casual_conversation"
        if GRATITUDE_PATTERN.match(cleaned):
            return "casual_conversation"
        if ACKNOWLEDGEMENT_PATTERN.match(cleaned):
            return "casual_conversation"
        if JOKES_PATTERN.search(cleaned):
            return "casual_conversation"

        # 2. Capability / Help queries
        if CAPABILITIES_PATTERN.search(cleaned):
            return "capability_question"

        # 3. Artifact generation
        if any(lower.startswith(p) for p in ["generate an srs", "generate srs", "create srs", "generate user stories", "create user story", "create use case", "generate traceability"]):
            return "artifact_generation"
        if "generate" in lower and any(w in lower for w in ["srs", "user stories", "use cases", "traceability matrix"]):
            return "artifact_generation"

        # 4. SDLC queries
        if any(w in lower for w in ["sdlc", "methodology", "waterfall", "agile-devsecops", "v-model", "spiral model"]):
            return "sdlc_analysis"
        if "which lifecycle" in lower or "software development lifecycle" in lower:
            return "sdlc_analysis"

        # 5. Requirement quality / Ambiguity analysis
        if any(w in lower for w in ["ambiguity", "ambiguous", "testability", "quality of this requirement", "check this requirement for ambiguity", "analyze this requirement for ambiguity"]):
            return "requirement_analysis"
        if lower.startswith("analyze this requirement") or lower.startswith("validate this requirement"):
            return "requirement_analysis"

        # 6. Specific governance / security / privacy / compliance / risk questions
        if "security requirement" in lower or "security considerations" in lower or "what security" in lower:
            return "security_analysis"
        if "privacy requirement" in lower or "privacy considerations" in lower or "what privacy" in lower:
            return "privacy_analysis"
        if "compliance consideration" in lower or "regulatory compliance" in lower or "what compliance" in lower or "hipaa compliance" in lower or "does this comply" in lower:
            return "compliance_analysis"
        if "what risk" in lower or "hazard analysis" in lower or "what are the risks" in lower or "risk assessment" in lower:
            return "risk_analysis"

        # 7. Requirement Extraction & Elicitation statements
        # Statements where the user is expressing what a healthcare system/role should or must do
        req_indicators = [
            "should only", "shall only", "shall be able to", "should be able to",
            "must be able to", "shall restrict", "should restrict", "must restrict",
            "the system shall", "the system should", "the system must",
            "the application shall", "the application should", "the platform shall",
            "build a patient portal", "build an ehr", "develop a portal",
            "doctors should", "doctors shall", "nurses should", "nurses shall",
            "physicians shall", "patients should", "patients can", "patients shall",
            "users must be able to", "when a serum", "before exchanging clinical records"
        ]
        if any(ind in lower for ind in req_indicators):
            return "requirement_extraction"

        # 8. Healthcare Knowledge Questions (definitions, concepts, standards)
        # e.g., "What is RBAC?", "What is FHIR?", "What is HIPAA?", "Explain DICOM", "What is break-glass access?"
        knowledge_starters = [
            "what is rbac", "what is fhir", "what is hipaa", "what is dicom", "what is pacs",
            "what is samd", "what is 42 cfr", "what is cures act", "what is information blocking",
            "what is atna", "what is iec 62304", "what is iso 14971", "what is uscdi",
            "what is minimum necessary", "what is break-glass", "what is safe harbor",
            "explain rbac", "explain fhir", "explain hipaa", "explain break-glass"
        ]
        if any(ks in lower for ks in knowledge_starters):
            return "healthcare_knowledge"

        # 9. General non-healthcare tech / general chat questions
        # e.g. "What is Python?", "How does quicksort work?", "Write a binary search in Java", "Tell me about cars"
        # If it has NO healthcare terms and is asking general things:
        has_hc = cls.contains_healthcare_context(lower)
        if not has_hc:
            # If the user is asking a general definition or code question
            if any(lower.startswith(q) for q in ["what is ", "who is ", "how to ", "how do i ", "can you write ", "explain "]):
                return "general_conversation"
            # If it's a short non-healthcare general statement
            if len(cleaned.split()) <= 4:
                return "casual_conversation"

        # 10. Check conversation history context
        if conversation_history and len(conversation_history) > 0:
            last_msg = conversation_history[-1].get("content", "").lower()
            if cls.contains_healthcare_context(last_msg):
                # Contextual follow-up like "Give me an example" or "Why?" or "Explain further"
                if any(lower.startswith(p) for p in ["give me an example", "for example", "why?", "tell me more", "how so", "what else"]):
                    return "healthcare_knowledge"

        return None

    @classmethod
    async def route(
        cls,
        prompt: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Main entrypoint: Routes prompt to structured intent metadata.
        Uses deterministic rules first, falls back to local Qwen for ambiguous queries.
        """
        # 1. Deterministic evaluation (sub-millisecond)
        detected_intent = cls.match_deterministic_rules(prompt, conversation_history)

        # 2. Fallback to lightweight Qwen classification if ambiguous
        if not detected_intent:
            detected_intent = await cls._classify_with_qwen(prompt)

        # Retrieve configuration
        config = INTENT_CONFIG.get(detected_intent, INTENT_CONFIG["casual_conversation"])

        logger.info(f"IntentRouter mapped prompt '{prompt[:60]}...' -> intent: {detected_intent}, mode: {config['mode']}, use_rag: {config['use_rag']}")

        return {
            "intent": detected_intent,
            "use_rag": config["use_rag"],
            "mode": config["mode"],
            "display_badge": config["display_badge"],
            "agents": config["agents"]
        }

    @classmethod
    async def _classify_with_qwen(cls, prompt: str) -> str:
        """
        Ultra-fast Qwen classification for edge/ambiguous cases.
        """
        system = (
            "You are an intent classification engine. Classify the user prompt into exactly ONE of these intents:\n"
            "- casual_conversation (greetings, jokes, general chat, pleasantries)\n"
            "- general_conversation (general non-healthcare questions e.g. general programming, history)\n"
            "- capability_question (questions asking what you can do or how you work)\n"
            "- healthcare_knowledge (questions about healthcare concepts, regulations, standards e.g. FHIR, HIPAA, RBAC)\n"
            "- requirement_extraction (statements specifying what a healthcare software system or user role must/should do)\n"
            "- requirement_analysis (evaluating requirement ambiguity, quality, testability)\n"
            "- security_analysis (questions about healthcare cybersecurity, authentication, encryption, break-glass)\n"
            "- privacy_analysis (questions about healthcare privacy, patient consent, PHI de-identification)\n"
            "- compliance_analysis (questions about HIPAA, FDA, HITECH, or regulatory compliance)\n"
            "- risk_analysis (questions about clinical risks, patient hazards, ISO 14971)\n"
            "- sdlc_analysis (questions about software development lifecycle models like Agile, V-Model, DevSecOps)\n"
            "- artifact_generation (requests to generate SRS, user stories, use cases, or matrices)\n\n"
            "Output ONLY a JSON object: {\"intent\": \"<chosen_intent>\"}."
        )

        user_content = f"User prompt: \"{prompt}\""

        try:
            res = await llm_service.generate_json(
                prompt=user_content,
                system_prompt=system,
                expected_keys=["intent"],
                fallback={"intent": "healthcare_knowledge" if cls.contains_healthcare_context(prompt) else "casual_conversation"}
            )
            intent = res.get("intent", "casual_conversation")
            if intent in INTENT_CONFIG:
                return intent
        except Exception as e:
            logger.warning(f"Qwen intent classification error: {e}")

        # Default fallback based on presence of healthcare keywords
        return "healthcare_knowledge" if cls.contains_healthcare_context(prompt) else "casual_conversation"

intent_router = IntentRouter()
