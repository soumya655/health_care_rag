import json
import uuid
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.database.connection import get_db
from app.database.models import StakeholderInterview, InterviewMessage
from app.schemas import (
    InterviewStartRequest, InterviewRespondRequest, InterviewOut, InterviewMessageOut
)
from app.agents.stakeholder_agent import StakeholderInteractionAgent
from app.utils.audit_logger import record_audit_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/interviews", tags=["Stakeholder Interviews"])

@router.post("/start", response_model=InterviewOut)
async def start_interview(request: InterviewStartRequest, db: AsyncSession = Depends(get_db)):
    """
    Initializes a new adaptive stakeholder requirements-gathering interview session.
    """
    interview_id = f"INT-{uuid.uuid4().hex[:8].upper()}"
    interview = StakeholderInterview(
        id=interview_id,
        title=request.title,
        stakeholder_role=request.stakeholder_role,
        clinical_domain=request.clinical_domain,
        status="Active",
        summary=f"Elicitation session with {request.stakeholder_role} for {request.clinical_domain}."
    )
    db.add(interview)

    # If initial statement provided, create opening user message and generate first adaptive turn
    if request.initial_statement:
        msg_user = InterviewMessage(
            interview_id=interview_id,
            role="user",
            content=request.initial_statement
        )
        db.add(msg_user)

        # Agent processes turn
        agent_res = await StakeholderInteractionAgent.process_turn(
            conversation_history=[],
            current_user_message=request.initial_statement,
            stakeholder_role=request.stakeholder_role,
            clinical_domain=request.clinical_domain or "Clinical Care"
        )

        msg_agent = InterviewMessage(
            interview_id=interview_id,
            role="assistant",
            content=agent_res.get("agent_reply", "Thank you. Let's delve into the clinical details."),
            dimensions_explored=json.dumps(agent_res.get("dimensions_explored", [])),
            follow_up_needed=len(agent_res.get("targeted_follow_ups", [])) > 0,
            suggested_follow_ups=json.dumps(agent_res.get("targeted_follow_ups", []))
        )
        db.add(msg_agent)

    await db.commit()
    await db.refresh(interview)

    # Record audit
    await record_audit_event(
        db=db,
        event_type="INTERVIEW_STARTED",
        action=f"Started interview {interview_id}",
        user_id=request.stakeholder_role,
        target_entity="StakeholderInterview",
        target_id=interview_id
    )

    # Re-fetch with loaded messages
    stmt = (
        select(StakeholderInterview)
        .where(StakeholderInterview.id == interview_id)
        .options(selectinload(StakeholderInterview.messages))
    )
    res = await db.execute(stmt)
    full_interview = res.scalars().first()

    # Format messages
    msgs_out = [
        InterviewMessageOut(
            id=m.id,
            role=m.role,
            content=m.content,
            dimensions_explored=json.loads(m.dimensions_explored or "[]"),
            follow_up_needed=m.follow_up_needed,
            suggested_follow_ups=json.loads(m.suggested_follow_ups or "[]"),
            timestamp=m.timestamp
        )
        for m in full_interview.messages
    ]

    return InterviewOut(
        id=full_interview.id,
        title=full_interview.title,
        stakeholder_role=full_interview.stakeholder_role,
        clinical_domain=full_interview.clinical_domain,
        status=full_interview.status,
        summary=full_interview.summary,
        extracted_req_count=full_interview.extracted_req_count,
        created_at=full_interview.created_at,
        updated_at=full_interview.updated_at,
        messages=msgs_out
    )

@router.post("/{interview_id}/respond", response_model=InterviewOut)
async def respond_interview(
    interview_id: str,
    request: InterviewRespondRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Submits a response to an ongoing interview turn, triggering adaptive follow-up analysis.
    """
    stmt = (
        select(StakeholderInterview)
        .where(StakeholderInterview.id == interview_id)
        .options(selectinload(StakeholderInterview.messages))
    )
    res = await db.execute(stmt)
    interview = res.scalars().first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found.")

    # Save user message
    user_msg = InterviewMessage(
        interview_id=interview_id,
        role="user",
        content=request.message
    )
    db.add(user_msg)

    # Prepare conversation history for agent
    history = [
        {"role": m.role, "content": m.content}
        for m in interview.messages
    ]

    # Run adaptive agent
    agent_res = await StakeholderInteractionAgent.process_turn(
        conversation_history=history,
        current_user_message=request.message,
        stakeholder_role=interview.stakeholder_role,
        clinical_domain=interview.clinical_domain or "Clinical Care"
    )

    # Save agent response
    agent_msg = InterviewMessage(
        interview_id=interview_id,
        role="assistant",
        content=agent_res.get("agent_reply", "Understood. Please provide additional context."),
        dimensions_explored=json.dumps(agent_res.get("dimensions_explored", [])),
        follow_up_needed=len(agent_res.get("targeted_follow_ups", [])) > 0,
        suggested_follow_ups=json.dumps(agent_res.get("targeted_follow_ups", []))
    )
    db.add(agent_msg)

    # Update candidate req count
    cand_reqs = agent_res.get("candidate_requirements", [])
    if cand_reqs:
        interview.extracted_req_count += len(cand_reqs)

    await db.commit()

    # Re-fetch
    res = await db.execute(stmt)
    updated_interview = res.scalars().first()

    msgs_out = [
        InterviewMessageOut(
            id=m.id,
            role=m.role,
            content=m.content,
            dimensions_explored=json.loads(m.dimensions_explored or "[]"),
            follow_up_needed=m.follow_up_needed,
            suggested_follow_ups=json.loads(m.suggested_follow_ups or "[]"),
            timestamp=m.timestamp
        )
        for m in updated_interview.messages
    ]

    return InterviewOut(
        id=updated_interview.id,
        title=updated_interview.title,
        stakeholder_role=updated_interview.stakeholder_role,
        clinical_domain=updated_interview.clinical_domain,
        status=updated_interview.status,
        summary=updated_interview.summary,
        extracted_req_count=updated_interview.extracted_req_count,
        created_at=updated_interview.created_at,
        updated_at=updated_interview.updated_at,
        messages=msgs_out
    )

@router.get("", response_model=List[InterviewOut])
async def list_interviews(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(StakeholderInterview)
        .options(selectinload(StakeholderInterview.messages))
        .order_by(StakeholderInterview.created_at.desc())
    )
    res = await db.execute(stmt)
    interviews = res.scalars().all()
    out = []
    for intv in interviews:
        msgs_out = [
            InterviewMessageOut(
                id=m.id,
                role=m.role,
                content=m.content,
                dimensions_explored=json.loads(m.dimensions_explored or "[]"),
                follow_up_needed=m.follow_up_needed,
                suggested_follow_ups=json.loads(m.suggested_follow_ups or "[]"),
                timestamp=m.timestamp
            )
            for m in intv.messages
        ]
        out.append(InterviewOut(
            id=intv.id,
            title=intv.title,
            stakeholder_role=intv.stakeholder_role,
            clinical_domain=intv.clinical_domain,
            status=intv.status,
            summary=intv.summary,
            extracted_req_count=intv.extracted_req_count,
            created_at=intv.created_at,
            updated_at=intv.updated_at,
            messages=msgs_out
        ))
    return out

@router.get("/{interview_id}", response_model=InterviewOut)
async def get_interview(interview_id: str, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(StakeholderInterview)
        .where(StakeholderInterview.id == interview_id)
        .options(selectinload(StakeholderInterview.messages))
    )
    res = await db.execute(stmt)
    intv = res.scalars().first()
    if not intv:
        raise HTTPException(status_code=404, detail="Interview not found.")

    msgs_out = [
        InterviewMessageOut(
            id=m.id,
            role=m.role,
            content=m.content,
            dimensions_explored=json.loads(m.dimensions_explored or "[]"),
            follow_up_needed=m.follow_up_needed,
            suggested_follow_ups=json.loads(m.suggested_follow_ups or "[]"),
            timestamp=m.timestamp
        )
        for m in intv.messages
    ]
    return InterviewOut(
        id=intv.id,
        title=intv.title,
        stakeholder_role=intv.stakeholder_role,
        clinical_domain=intv.clinical_domain,
        status=intv.status,
        summary=intv.summary,
        extracted_req_count=intv.extracted_req_count,
        created_at=intv.created_at,
        updated_at=intv.updated_at,
        messages=msgs_out
    )
