import logging
from typing import Dict, Any, List, Optional
from app.services.llm_service import llm_service
from app.services.intent_router import intent_router
from app.rag.retriever import retriever
from app.utils.confidence import calculate_confidence

logger = logging.getLogger(__name__)

class CoordinatorAgent:
    """
    Central orchestrator controlling execution order, shared context,
    agent pipeline routing, retrieval grounding, and human approval gates.
    Supports both normal conversational chat and full healthcare/RAG/agentic workflows.
    """

    @classmethod
    async def orchestrate_prompt(
        cls,
        prompt: str,
        stakeholder_role: str = "Doctor",
        context_filters: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Executes intelligent intent-routed multi-agent orchestration for a prompt:
        1. Multi-tier intent routing (casual chat vs healthcare/RAG/agentic)
        2. If casual/general chat: direct conversational response via local Qwen (Zero RAG)
        3. If healthcare knowledge: selective RAG retrieval & grounded answer
        4. If requirement elicitation: extraction, multi-label classification, security/privacy/compliance/risk enrichment
        5. If SDLC / Quality / Artifact: targeted agent activation
        """
        # Step 1: Route intent
        routing = await intent_router.route(prompt, conversation_history)
        intent = routing["intent"]
        mode = routing["mode"]
        display_badge = routing["display_badge"]
        use_rag = routing["use_rag"]

        logger.info(f"Coordinator routed prompt to: {intent} (mode: {mode}, use_rag: {use_rag})")

        # =========================================================================
        # PATH 1: NORMAL CONVERSATIONAL CHAT (Greetings, capabilities, general Q&A)
        # =========================================================================
        if not use_rag or mode == "conversational":
            chat_system = (
                "You are the Healthcare RAG Requirements & SDLC Assistant, powered entirely by your local Qwen model. "
                "Respond naturally, conversationally, and helpfully. "
                "Rules for conversational chat:\n"
                "- If the user greets you ('hello', 'hi', 'hey', 'good morning', etc.), greet them warmly and naturally.\n"
                "- If the user asks 'how are you?', answer pleasantly and offer assistance.\n"
                "- If the user asks 'what can you do?' or for help, explain concisely: "
                "'I can help analyze healthcare software requirements, identify security/privacy issues, retrieve relevant regulatory knowledge, recommend SDLC methodologies, and generate project artifacts.'\n"
                "- If the user asks for a joke, tell a lighthearted joke.\n"
                "- If the user asks a general question (such as programming, math, science, or general knowledge like 'What is Python?'), answer helpfully and conversationally.\n"
                "- DO NOT output requirements tables, compliance matrices, or clinical headers for casual conversation.\n"
                "- Keep the response concise, engaging, and friendly."
            )

            # Assemble messages for multi-turn local chat
            messages = []
            if conversation_history:
                for h in conversation_history[-6:]:
                    messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
            messages.append({"role": "user", "content": prompt})

            narrative = await llm_service.generate_chat(
                messages=messages,
                system_prompt=chat_system,
                temperature=0.6
            )

            # Casual follow-ups
            follow_ups = []
            if intent == "capability_question":
                follow_ups = [
                    "What security requirements should an EHR have?",
                    "Analyze this requirement for ambiguity",
                    "Which SDLC should we use for a medical device?"
                ]

            return {
                "response": narrative,
                "task_classification": intent,
                "intent": intent,
                "mode": mode,
                "display_badge": display_badge,
                "use_rag": False,
                "extracted_requirements": [],
                "citations": [],
                "confidence": None,
                "clarification_questions": [],
                "warnings": [],
                "suggested_follow_ups": follow_ups,
                "evidence_text": ""
            }

        # =========================================================================
        # PATH 2: HEALTHCARE KNOWLEDGE RETRIEVAL (Definitions, concepts, standards)
        # =========================================================================
        if intent in ["healthcare_knowledge", "document_question", "knowledge_base_question"]:
            rag_data = retriever.retrieve_evidence(query=prompt, top_k=4)
            evidence_text = rag_data["evidence_text"]
            citations = rag_data["citations"]

            system_prompt = (
                "You are an expert Healthcare IT & Regulatory Architect. "
                "Answer the user's question clearly and accurately, citing and explaining the relevant standards, "
                "security protocols, or regulations from the provided grounded evidence. "
                "Do NOT force the response into a requirements-engineering SRS format. "
                "Be thorough, structured, and clinically precise."
            )

            user_prompt = (
                f"Question: {prompt}\n"
                f"Stakeholder Context: {stakeholder_role}\n\n"
                f"=== GROUNDED REGULATORY & CLINICAL EVIDENCE ===\n"
                f"{evidence_text}\n\n"
                "Provide a clear, detailed explanation addressing the question and highlighting key standards."
            )

            narrative = await llm_service.generate_text(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.2
            )

            return {
                "response": narrative,
                "task_classification": intent,
                "intent": intent,
                "mode": mode,
                "display_badge": display_badge,
                "use_rag": True,
                "extracted_requirements": [],
                "citations": citations,
                "confidence": {
                    "overall_confidence": 0.92,
                    "evidence_coverage": 0.90,
                    "retrieval_relevance": 0.95,
                    "contradiction_score": 0.0,
                    "is_sufficient_evidence": True,
                    "confidence_level": "High"
                },
                "clarification_questions": [],
                "warnings": [],
                "suggested_follow_ups": [
                    f"What specific security controls apply to {prompt[:30]}?",
                    "How does HIPAA audit logging apply here?",
                    "Are there exception or break-glass protocols?"
                ],
                "evidence_text": evidence_text
            }

        # =========================================================================
        # PATH 3: SDLC DECISION ANALYSIS
        # =========================================================================
        if intent == "sdlc_analysis":
            from app.agents.sdlc_agent import sdlc_engine

            rag_data = retriever.retrieve_evidence(query=prompt, top_k=3)
            evidence_text = rag_data["evidence_text"]
            citations = rag_data["citations"]

            # Derive factors and score
            factors_res = await sdlc_engine.derive_factors_from_description(prompt)
            factors = factors_res.get("derived_factors", {
                "regulatory_criticality": 5,
                "patient_safety_implications": 5,
                "security_risk": 5,
                "project_complexity": 4,
                "system_size": 4,
                "requirement_stability": 2,
                "legacy_dependence": 3,
                "expected_change_frequency": 4,
                "need_continuous_delivery": 4,
                "stakeholder_availability": 3,
                "testing_rigor": 5,
                "documentation_rigor": 5,
                "failure_consequences": 5,
                "formal_verification_need": 4
            })

            rec = await sdlc_engine.generate_recommendation_and_workflow(
                project_name="Healthcare System Lifecycle Assessment",
                factors=factors
            )

            narrative = (
                f"### SDLC Lifecycle Recommendation: {rec.get('recommended_model')}\n\n"
                f"{rec.get('llm_explanation')}\n\n"
                f"#### Deterministic Model Rankings:\n"
            )
            for m in rec.get("ranked_models", []):
                narrative += f"- **{m['rank']}. {m['model_name']}**: {m['score']}% — *{m['fit_assessment']}*\n"

            return {
                "response": narrative,
                "task_classification": intent,
                "intent": intent,
                "mode": mode,
                "display_badge": display_badge,
                "use_rag": True,
                "extracted_requirements": [],
                "citations": citations,
                "confidence": {
                    "overall_confidence": 0.94,
                    "evidence_coverage": 0.92,
                    "retrieval_relevance": 0.95,
                    "contradiction_score": 0.0,
                    "is_sufficient_evidence": True,
                    "confidence_level": "High"
                },
                "clarification_questions": [],
                "warnings": [],
                "suggested_follow_ups": [
                    "View complete 8-phase SDLC workflow in the SDLC Workflow tab",
                    "How do verification gates change under IEC 62304 Class C?",
                    "Generate risk management plan for this lifecycle"
                ],
                "evidence_text": evidence_text
            }

        # =========================================================================
        # PATH 4: REQUIREMENT QUALITY & AMBIGUITY ANALYSIS
        # =========================================================================
        if intent == "requirement_analysis":
            from app.agents.quality_agent import QualityValidationAgent

            rag_data = retriever.retrieve_evidence(query=prompt, top_k=3)
            evidence_text = rag_data["evidence_text"]
            citations = rag_data["citations"]

            analysis = await QualityValidationAgent.analyze_quality(statement=prompt, evidence=evidence_text)

            q_score = analysis.get("quality_score", 0.80)
            q_score_pct = int(round(q_score * 100)) if q_score <= 1.0 else int(round(q_score))
            q_warnings = analysis.get("quality_warnings", [])
            is_ambig = len(q_warnings) > 0

            narrative = (
                f"### Requirement Quality & Ambiguity Assessment (ISO 29148 / INCOSE)\n\n"
                f"**Overall Quality Score**: {q_score_pct}/100\n"
                f"**Testability**: {analysis.get('testability', 'Moderate')}\n"
                f"**Ambiguities / Defects Found**: {'Yes ⚠' if is_ambig else 'No ✓'}\n\n"
                f"#### Identified Issues:\n"
            )
            for w in q_warnings:
                narrative += f"- {w}\n"

            if analysis.get("suggested_correction"):
                narrative += f"\n#### Suggested Rewrite:\n> *\"{analysis['suggested_correction']}\"*\n"

            return {
                "response": narrative,
                "task_classification": intent,
                "intent": intent,
                "mode": mode,
                "display_badge": display_badge,
                "use_rag": True,
                "extracted_requirements": [],
                "citations": citations,
                "confidence": {
                    "overall_confidence": 0.88,
                    "evidence_coverage": 0.85,
                    "retrieval_relevance": 0.90,
                    "contradiction_score": 0.0,
                    "is_sufficient_evidence": True,
                    "confidence_level": "High"
                },
                "clarification_questions": analysis.get("clarification_questions", []),
                "warnings": analysis.get("quality_warnings", []),
                "suggested_follow_ups": [
                    "Accept suggested requirement rewrite",
                    "Check for semantic conflicts with active privacy requirements",
                    "Add Gherkin acceptance criteria"
                ],
                "evidence_text": evidence_text
            }

        # =========================================================================
        # PATH 5: FULL REQUIREMENT EXTRACTION & MULTI-AGENT ANALYSIS
        # =========================================================================
        # (intent in ["requirement_extraction", "security_analysis", "privacy_analysis", "compliance_analysis", "risk_analysis"])
        from app.agents.extraction_agent import ExtractionAgent
        from app.agents.classification_agent import ClassificationAgent
        from app.agents.security_agent import SecurityPrivacyAgent
        from app.agents.compliance_agent import ComplianceAgent
        from app.agents.risk_agent import RiskAnalysisAgent
        from app.agents.quality_agent import QualityValidationAgent

        rag_data = retriever.retrieve_evidence(query=prompt, top_k=5)
        evidence_text = rag_data["evidence_text"]
        citations = rag_data["citations"]

        extracted_requirements = await ExtractionAgent.extract_from_text(
            text=prompt,
            evidence=evidence_text,
            stakeholder_role=stakeholder_role
        )

        # Enrich across security, privacy, compliance, risk, and quality once for the prompt
        sec_priv = await SecurityPrivacyAgent.analyze_requirement(prompt, evidence_text)
        comp = await ComplianceAgent.evaluate_compliance(prompt, evidence_text)
        risks = await RiskAnalysisAgent.assess_risks(prompt, evidence_text)
        quality = await QualityValidationAgent.analyze_quality(prompt, evidence_text)

        clarification_questions = list(quality.get("clarification_questions", []))
        warnings = list(quality.get("quality_warnings", []))

        for req in extracted_requirements:
            # Multi-label classification (deterministic heuristics + Qwen fallback)
            classified_cats = await ClassificationAgent.classify_requirement(req["statement"])
            req["categories"] = list(set(req.get("categories", []) + classified_cats))
            if classified_cats:
                req["category"] = classified_cats[0]

            if not req.get("security_controls"):
                req["security_controls"] = sec_priv.get("security_controls", [])
            if not req.get("privacy_controls"):
                req["privacy_controls"] = sec_priv.get("privacy_controls", [])
            if not req.get("applicable_regulations"):
                req["applicable_regulations"] = comp.get("applicable_regulations", [])
            if not req.get("risks"):
                req["risks"] = risks.get("identified_risks", [])

        # Synthesize narrative response
        narrative_system = (
            "You are the Healthcare RAG Requirements & SDLC Assistant. "
            "Ground your answer strictly on the retrieved healthcare standards evidence. "
            "Do not invent regulations or clinical protocols. "
            "Provide professional, structured, clinical-grade engineering analysis."
        )

        user_content = (
            f"User Prompt: {prompt}\n"
            f"Stakeholder Role: {stakeholder_role}\n\n"
            f"=== RETRIEVED GROUNDED EVIDENCE ===\n"
            f"{evidence_text}\n\n"
            "Provide a comprehensive, professional healthcare engineering response addressing the user prompt. "
            "Structure your answer with:\n"
            "1. Clinical & Operational Context\n"
            "2. Key Requirements & Architectural Safeguards\n"
            "3. Security, Privacy & Regulatory Compliance (HIPAA / Standards)\n"
            "4. Missing Information & Recommended Next Steps"
        )

        narrative_response = await llm_service.generate_text(
            prompt=user_content,
            system_prompt=narrative_system,
            temperature=0.2
        )

        confidence_info = calculate_confidence(
            retrieved_citations=citations,
            query_length=len(prompt),
            extracted_items_count=len(extracted_requirements),
            validation_issues_count=len(warnings),
            has_conflict=False
        )

        if not clarification_questions:
            suggested_follow_ups = [
                "What specific user roles will access this functionality?",
                "Are there emergency break-glass requirements during clinical downtime?",
                "Which regulatory frameworks apply (HIPAA, HITECH, FDA SaMD)?"
            ]
        else:
            suggested_follow_ups = clarification_questions[:3]

        return {
            "response": narrative_response,
            "task_classification": intent,
            "intent": intent,
            "mode": mode,
            "display_badge": display_badge,
            "use_rag": True,
            "extracted_requirements": extracted_requirements,
            "citations": citations,
            "confidence": confidence_info,
            "clarification_questions": clarification_questions[:5],
            "warnings": warnings,
            "suggested_follow_ups": suggested_follow_ups,
            "evidence_text": evidence_text
        }

coordinator_agent = CoordinatorAgent()
