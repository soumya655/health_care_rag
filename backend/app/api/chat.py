import json
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.connection import get_db
from app.database.models import Requirement, RequirementVersion, AuditEvent
from app.schemas import ChatRequest, ChatResponse
from app.agents.coordinator import coordinator_agent
from app.utils.audit_logger import record_audit_event
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("", response_model=ChatResponse)
async def process_chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Main conversational prompt endpoint.
    Orchestrates RAG retrieval, multi-agent analysis, local Qwen inference, and persistence.
    """
    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt must not be empty.")

    try:
        # Convert conversation history to list of dicts
        history_list = None
        if request.conversation_history:
            history_list = [{"role": m.role, "content": m.content} for m in request.conversation_history]

        # Run coordinator orchestration
        result = await coordinator_agent.orchestrate_prompt(
            prompt=request.prompt,
            stakeholder_role=request.stakeholder_role or "Doctor",
            context_filters=request.context_filters,
            conversation_history=history_list
        )

        # Persist any extracted requirements automatically into database
        existing_ids_res = await db.execute(select(Requirement.id))
        existing_ids = set(existing_ids_res.scalars().all())
        max_num = 0
        for eid in existing_ids:
            if eid.startswith("REQ-") and eid[4:].isdigit():
                max_num = max(max_num, int(eid[4:]))

        saved_req_cards = []
        for req_data in result.get("extracted_requirements", []):
            req_id = req_data.get("id")
            if not req_id or req_id in existing_ids:
                max_num += 1
                req_id = f"REQ-{max_num:03d}"
                req_data["id"] = req_id
            existing_ids.add(req_id)
            new_req = Requirement(
                id=req_id,
                title=req_data.get("title", "Clinical Feature"),
                statement=req_data.get("statement", ""),
                description=req_data.get("description", ""),
                category=req_data.get("category", "Functional"),
                categories=json.dumps(req_data.get("categories", ["Functional"])),
                source_stakeholder=req_data.get("source_stakeholder", request.stakeholder_role),
                source_document="Natural Language Chat",
                business_justification=req_data.get("business_justification", ""),
                priority=req_data.get("priority", "Medium"),
                dependencies=json.dumps(req_data.get("dependencies", [])),
                assumptions=json.dumps(req_data.get("assumptions", [])),
                acceptance_criteria=json.dumps(req_data.get("acceptance_criteria", [])),
                applicable_regulations=json.dumps(req_data.get("applicable_regulations", [])),
                security_controls=json.dumps(req_data.get("security_controls", [])),
                privacy_controls=json.dumps(req_data.get("privacy_controls", [])),
                risks=json.dumps(req_data.get("risks", [])),
                confidence=req_data.get("confidence", 0.85),
                approval_status="Draft"
            )
            db.add(new_req)
            version = RequirementVersion(
                requirement_id=req_id,
                version_number=1,
                changes_summary="Initial extraction from conversational chat",
                snapshot_json=json.dumps(req_data),
                updated_by="Coordinator Agent"
            )
            db.add(version)
            saved_req_cards.append(req_data)

        if saved_req_cards:
            await db.commit()

        # Safe confidence score for audit
        conf_val = 1.0
        if result.get("confidence") and isinstance(result["confidence"], dict):
            conf_val = result["confidence"].get("overall_confidence", 1.0)

        # Record audit event
        await record_audit_event(
            db=db,
            event_type="USER_PROMPT",
            action=f"Chat query executed ({result.get('intent', result['task_classification'])})",
            user_id=request.stakeholder_role or "Doctor",
            target_entity="Chat",
            target_id=request.conversation_id or "session-default",
            details={
                "prompt": request.prompt[:150],
                "intent": result.get("intent", "casual_conversation"),
                "mode": result.get("mode", "conversational"),
                "use_rag": result.get("use_rag", False),
                "citations_count": len(result.get("citations", [])),
                "extracted_req_count": len(saved_req_cards),
                "confidence": conf_val
            }
        )

        return ChatResponse(
            response=result["response"],
            task_classification=result["task_classification"],
            intent=result.get("intent", "casual_conversation"),
            mode=result.get("mode", "conversational"),
            display_badge=result.get("display_badge", "Local Qwen · Conversational"),
            use_rag=result.get("use_rag", False),
            extracted_requirements=result.get("extracted_requirements", []),
            citations=result.get("citations", []),
            confidence=result.get("confidence"),
            clarification_questions=result.get("clarification_questions", []),
            warnings=result.get("warnings", []),
            suggested_follow_ups=result.get("suggested_follow_ups", []),
            model_version=settings.OLLAMA_MODEL,
            kb_version=settings.KB_VERSION
        )

    except Exception as e:
        logger.error(f"Chat processing error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")
