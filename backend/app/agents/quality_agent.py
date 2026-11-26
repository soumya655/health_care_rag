import logging
import re
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class QualityValidationAgent:
    """
    Evaluates requirements against ISO/IEC/IEEE 29148 quality attributes:
    atomicity, ambiguity, incompleteness, testability, feasibility, verifiability,
    actor consistency, RFC 2119 normative language, and missing policy parameters.

    Provides:
    - Fast deterministic per-requirement quality checks (<1ms)
    - 10-point independent requirement verification assessment
    - Prioritized Blocking / Non-blocking / Recommendation clarifications
    - Use-case coverage & omission analysis
    """

    WEAK_WORDS = [
        "quick", "quickly", "fast", "efficient", "efficiently", "user-friendly",
        "timely", "appropriate", "appropriately", "adequate", "adequately",
        "robust", "as soon as possible", "normally", "periodically", "sufficient",
        "easy", "easily", "intuitive", "reasonable", "secure enough", "as required",
        "seamless", "etc.", "wide range", "unidentified", "properly", "good",
    ]

    ABSOLUTE_UNVERIFIABLE_WORDS = [
        "always", "guarantee", "guaranteed", "regardless", "100% accurate",
        "never fail", "zero error", "all possible", "completely eliminate",
    ]

    ACTORS = [
        "doctor", "physician", "nurse", "patient", "pharmacist", "receptionist",
        "admin", "administrator", "clinician", "healthcare professional",
        "technologist", "user", "officer", "auditor", "staff", "provider",
        "system", "care team", "device",
    ]

    # Concepts that often require explicit configurable policy parameters
    PARAMETER_CHECKS = [
        (r"\b(session|inactive|timeout|inactivity)\b", r"\b\d+\s*(min|minute|minutes|sec|second|seconds|hour|hours)\b",
         "Session inactivity timeout duration is not specified (flag for configurable policy clarification).",
         "Non-blocking"),
        (r"\b(backup|backups)\b", r"\b(daily|hourly|weekly|\d+\s*(hour|hours|day|days)|rpo|rto)\b",
         "Backup frequency / RPO / RTO schedule is not specified (flag for stakeholder clarification).",
         "Non-blocking"),
        (r"\b(encrypt|encryption)\b", r"\b(aes|tls|fips|rsa|sha|256|1\.3)\b",
         "Specific encryption standard/cipher (e.g., TLS 1.3, AES-256) is not specified in the input.",
         "Non-blocking"),
        (r"\b(retain|retention|archive|outage|buffer)\b", r"\b\d+\s*(year|years|month|months|day|days|hour|hours|record|records|mb|gb)\b",
         "Data retention or offline buffering duration/capacity is not specified (confirm with stakeholders).",
         "Non-blocking"),
        (r"\b(notification|alert|notify)\b", r"\b\d+\s*(sec|second|seconds|min|minute|minutes|ms)\b",
         "Acceptable alert/notification delivery latency threshold is not specified.",
         "Non-blocking"),
        (r"\b(concurrent|concurrently|scale|scalability)\b", r"\b\d+\s*(user|users|device|devices|patient|patients|req|requests)\b",
         "Expected concurrent user/device capacity target is not specified.",
         "Non-blocking"),
    ]

    @classmethod
    def evaluate_deterministic(cls, statement: str, source_statement: str = "") -> Dict[str, Any]:
        """
        Fast deterministic ISO 29148 quality check (<1ms, zero LLM overhead).
        Detects weak adjectives, impossible absolutes, missing SHALL, missing actor,
        umbrella multi-action statements, and missing policy parameters without inventing numbers.
        """
        warnings: List[str] = []
        clarifications: List[str] = []
        missing_params: List[str] = []
        classified_clarifications: List[Dict[str, str]] = []
        stmt_lower = statement.lower()

        # 1. Weak/vague wording
        found_weak = [w for w in cls.WEAK_WORDS if re.search(r"\b" + re.escape(w) + r"\b", stmt_lower)]
        if found_weak:
            warnings.append(f"Ambiguous or subjective wording detected: {', '.join(found_weak)}.")
            q = f"Clarify measurable criteria to replace vague terms: {', '.join(found_weak)}."
            clarifications.append(q)
            classified_clarifications.append({
                "question": q,
                "severity": "Non-blocking",
                "reason": "Subjective terms reduce testability unless paired with stakeholder-approved criteria.",
            })

        # 2. Impossible absolutes / unfeasible guarantees
        found_abs = [w for w in cls.ABSOLUTE_UNVERIFIABLE_WORDS if re.search(r"\b" + re.escape(w) + r"\b", stmt_lower)]
        if found_abs:
            warnings.append(f"Unverifiable absolute claim detected ({', '.join(found_abs)}); replace with observable handling.")
            q = f"Replace absolute claim ({', '.join(found_abs)}) with realistic, testable error-handling or tolerance bounds."
            clarifications.append(q)
            classified_clarifications.append({
                "question": q,
                "severity": "Blocking",
                "reason": "Absolute guarantees (e.g., guaranteeing sensor accuracy regardless of device reliability) cannot be verified.",
            })

        # 3. RFC 2119 normative keyword
        if not re.search(r"\b(SHALL|MUST|SHOULD|MAY)\b", statement):
            warnings.append("Lacks RFC 2119 normative keyword ('SHALL').")
            q = "Confirm whether this capability is mandatory ('SHALL') or optional."
            clarifications.append(q)
            classified_clarifications.append({
                "question": q,
                "severity": "Non-blocking",
                "reason": "Missing normative verb.",
            })

        # 4. Actor check
        if not any(a in stmt_lower for a in cls.ACTORS):
            warnings.append("Missing explicit stakeholder/actor or system subject.")
            q = "Specify which authorized actor or role initiates or is governed by this requirement."
            clarifications.append(q)
            classified_clarifications.append({
                "question": q,
                "severity": "Blocking",
                "reason": "Actor responsibility is unclear.",
            })

        # 5. Atomicity check (detect bundled multi-action lists)
        comma_count = statement.count(",")
        if len(statement) > 240 or (comma_count >= 3 and " and " in stmt_lower):
            warnings.append("Potentially non-atomic statement covering multiple actions; consider splitting.")

        # 6. Missing policy parameters (flag rather than inventing values)
        combined_text = f"{statement} {source_statement}".lower()
        for concept_pat, value_pat, note, severity in cls.PARAMETER_CHECKS:
            if re.search(concept_pat, stmt_lower) and not re.search(value_pat, combined_text):
                missing_params.append(note)
                clarifications.append(note)
                classified_clarifications.append({
                    "question": note,
                    "severity": severity,
                    "reason": "Quantitative threshold omitted from use case; do not invent numeric SLA.",
                })

        # Score computation
        penalty = (len(warnings) * 0.12) + (len(missing_params) * 0.05)
        quality_score = round(max(0.40, min(0.98, 0.96 - penalty)), 2)

        if warnings:
            ambiguity_status = "Needs Clarification"
            testability = "Moderate" if len(warnings) <= 1 else "Low (Clarification Needed)"
        elif missing_params:
            ambiguity_status = "Needs Policy Parameter"
            testability = "High (Configurable Policy)"
        else:
            ambiguity_status = "Clear"
            testability = "High"

        return {
            "quality_score": quality_score,
            "testability": testability,
            "ambiguity_status": ambiguity_status,
            "quality_warnings": warnings,
            "missing_parameters": missing_params,
            "clarification_questions": list(dict.fromkeys(clarifications)),
            "classified_clarifications": classified_clarifications,
            "suggested_correction": statement,
        }

    @classmethod
    def evaluate_requirement_10point(
        cls,
        req: Dict[str, Any],
        use_case_analysis: Optional[Dict[str, Any]] = None,
        duplicate_detected: bool = False,
    ) -> Dict[str, Any]:
        """
        Independently assess a requirement across 10 ISO 29148 / engineering dimensions:
        1. Correctness against use case
        2. Correct actor
        3. Correct category
        4. Atomicity
        5. Clarity / lack of ambiguity
        6. Feasibility
        7. Verifiability
        8. Traceability
        9. Non-duplication
        10. Appropriate evidence and assumption handling

        Returns specific failure reasons and sets verification_state
        ('Generated', 'Needs clarification', 'Needs correction', 'Recommended') —
        NEVER automatically 'Verified by human'.
        """
        stmt = str(req.get("statement", "")).strip()
        stmt_lower = stmt.lower()
        cat = req.get("category", "Functional")
        actor = str(req.get("source_stakeholder", "")).strip()
        origin = req.get("origin", "Explicit")
        source_stmt = str(req.get("source_statement", "")).strip()
        ac = req.get("acceptance_criteria", []) or []
        det = cls.evaluate_deterministic(stmt, source_stmt)

        checks: Dict[str, Dict[str, Any]] = {}
        failures: List[str] = []

        # 1. Correctness against use case
        has_trace = bool(source_stmt)
        checks["correctness"] = {
            "passed": has_trace or origin in ("Implied", "Recommended", "Conditional"),
            "note": "Grounded in use case or explicitly marked as implied/recommended/conditional."
            if (has_trace or origin != "Explicit") else "No source sentence or rationale linked.",
        }

        # 2. Correct actor
        known_actors = (use_case_analysis or {}).get("actors", [])
        actor_ok = bool(actor) and (
            not known_actors
            or any(a.lower() in actor.lower() or actor.lower() in a.lower() for a in known_actors)
            or actor.lower() in ("system", "compliance officer", "security officer", "authorized user")
        )
        # Specific check: device connection status mentioned in RPM belongs to Patient, not Healthcare Professional
        if "connection status" in stmt_lower and "patient" in [a.lower() for a in known_actors]:
            if "professional" in actor.lower() or "doctor" in actor.lower():
                actor_ok = False
                failures.append("Actor mismatch: device connection status is specified for Patient, not Healthcare Professional.")
        checks["correct_actor"] = {
            "passed": actor_ok,
            "note": f"Actor '{actor}' aligns with use-case stakeholder map." if actor_ok else f"Actor '{actor}' does not match stated stakeholder responsibility.",
        }

        # 3. Correct category
        cat_ok = True
        cat_note = f"Classified under {cat}."
        if cat == "Regulatory & Compliance" and any(k in stmt_lower for k in ["pilot", "prototype", "adapt architecture"]):
            cat_ok = False
            cat_note = "Lifecycle/pilot evaluation is a project process constraint, not a Compliance Requirement (CR)."
            failures.append(cat_note)
        elif cat == "Functional" and any(k in stmt_lower for k in ["intermittent network", "usability", "response time", "latency"]):
            cat_ok = False
            cat_note = "Quality/resilience attributes belong under Non-Functional Requirements (NFR), not FR."
            failures.append(cat_note)
        checks["correct_category"] = {"passed": cat_ok, "note": cat_note}

        # 4. Atomicity
        non_atomic = any("non-atomic" in w.lower() for w in det["quality_warnings"])
        checks["atomicity"] = {
            "passed": not non_atomic,
            "note": "Single testable obligation." if not non_atomic else "Multiple bundled actions detected; split into atomic statements.",
        }
        if non_atomic:
            failures.append("Statement bundles multiple obligations; split into atomic requirements.")

        # 5. Clarity & lack of ambiguity
        ambig = any("ambiguous" in w.lower() or "vague" in w.lower() for w in det["quality_warnings"])
        checks["clarity"] = {
            "passed": not ambig,
            "note": "Clear, unambiguous wording." if not ambig else "; ".join(w for w in det["quality_warnings"] if "Ambiguous" in w),
        }

        # 6. Feasibility
        unfeasible = any("unverifiable absolute" in w.lower() for w in det["quality_warnings"])
        checks["feasibility"] = {
            "passed": not unfeasible,
            "note": "Technically feasible obligation." if not unfeasible else "Contains impossible guarantee (e.g., 'guarantee', 'regardless').",
        }
        if unfeasible:
            failures.append("Unfeasible absolute guarantee; rephrase as observable validation/error handling.")

        # 7. Verifiability (check statement + AC quality)
        ac_text = " ".join(str(x) for x in ac).lower()
        weak_ac = (not ac) or ("when executing" in ac_text and len(ac_text) < 85)
        verif_ok = not unfeasible and not ambig and not weak_ac
        checks["verifiability"] = {
            "passed": verif_ok,
            "note": "Observable and testable with concrete acceptance criteria." if verif_ok else "Needs observable acceptance criteria or measurable bounds.",
        }

        # 8. Traceability
        checks["traceability"] = {
            "passed": bool(source_stmt),
            "note": f"Traceable to: '{source_stmt[:80]}'" if source_stmt else "Missing source traceability.",
        }

        # 9. Non-duplication
        checks["non_duplication"] = {
            "passed": not duplicate_detected,
            "note": "Unique obligation." if not duplicate_detected else "Overlaps with another extracted requirement.",
        }

        # 10. Evidence & assumption handling
        has_assumptions = bool(req.get("assumptions")) or bool(det["missing_parameters"])
        ev_ok = bool(req.get("supporting_evidence")) or origin == "Explicit"
        checks["evidence_and_assumptions"] = {
            "passed": ev_ok,
            "note": (
                "Supported by use-case statement or RAG evidence; open parameters flagged."
                if ev_ok else "Low evidence strength; review assumptions before approval."
            ),
        }

        # Determine non-human verification_state (NEVER auto-verify)
        if failures or not actor_ok or not cat_ok or unfeasible:
            verification_state = "Needs correction"
        elif det["missing_parameters"] or ambig or req.get("ambiguity_status") == "Jurisdiction Unconfirmed" or origin == "Conditional":
            verification_state = "Needs clarification"
        elif origin == "Recommended":
            verification_state = "Recommended"
        else:
            verification_state = "Generated"

        return {
            "verification_state": verification_state,
            "quality_checks": checks,
            "failure_reasons": failures + det["quality_warnings"],
            "has_open_assumptions": has_assumptions,
            "deterministic_quality": det,
        }

    @classmethod
    def analyze_coverage_and_omissions(
        cls,
        use_case_analysis: Dict[str, Any],
        requirements: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Evaluate whether workflows, actors, external devices/systems, failure scenarios,
        and relevant categories from the use-case analysis are represented in the requirements.
        Does NOT penalize zero count when a category genuinely does not apply.
        """
        all_stmts = " ".join(r.get("statement", "").lower() for r in requirements)
        cats_present = {r.get("category", "Functional") for r in requirements}
        omissions: List[str] = []
        notes: List[str] = []

        # Check stated actors
        for actor in use_case_analysis.get("actors", []):
            a_low = actor.lower()
            if a_low not in ("system", "authorized user") and not any(
                a_low in (r.get("source_stakeholder", "").lower() + " " + r.get("statement", "").lower())
                for r in requirements
            ):
                omissions.append(f"Actor '{actor}' was identified in the use case but has no dedicated requirement.")

        # Check external devices / integrations
        if use_case_analysis.get("external_devices") and "Interface & Interoperability" not in cats_present:
            omissions.append("External devices/interfaces were identified, but no Interface Requirement (IR) is present.")

        # Check exceptional conditions / failures
        for exc in use_case_analysis.get("exceptional_conditions", []):
            exc_tokens = [t for t in re.findall(r"[a-z]{4,}", exc.lower()) if t not in {"system", "should", "handle"}]
            if exc_tokens and not any(tok in all_stmts for tok in exc_tokens[:3]):
                omissions.append(f"Exceptional condition '{exc}' may not be covered by an observable requirement.")

        # Check health data sensitivity -> SEC / PR
        if use_case_analysis.get("handles_health_data"):
            if "Security" not in cats_present:
                omissions.append("System handles patient health data, yet no Security Requirement (SEC) was generated.")
            if "Privacy" not in cats_present:
                omissions.append("System handles personal health data, yet no Privacy Requirement (PR) was generated.")
        else:
            if "Regulatory & Compliance" not in cats_present:
                notes.append("CR omitted appropriately: no regulated clinical/ePHI mandate established.")

        return {
            "omissions": omissions[:8],
            "coverage_notes": notes,
            "categories_covered": sorted(cats_present),
            "project_constraints_captured": use_case_analysis.get("project_constraints", []),
        }

    @classmethod
    async def analyze_quality(cls, statement: str, evidence: str = "") -> Dict[str, Any]:
        """
        Runs deterministic ISO 29148 checks and optional Qwen semantic refinement
        (used by the dedicated Quality & Ambiguity Analysis Center).
        """
        from app.services.llm_service import llm_service

        det = cls.evaluate_deterministic(statement)
        system = (
            "You are a Healthcare Requirements Quality & Verification Specialist. "
            "Analyze the given requirement for ambiguity, incompleteness, testability, and missing constraints. "
            "Do not invent numeric limits not present in the input. "
            "OUTPUT ONLY A JSON OBJECT with keys:\n"
            "{\n"
            "  \"quality_score\": 0.0 to 1.0,\n"
            "  \"ambiguity_findings\": [\"...\"],\n"
            "  \"incompleteness_findings\": [\"...\"],\n"
            "  \"testability_assessment\": \"High\" | \"Moderate\" | \"Untestable as written\",\n"
            "  \"suggested_correction\": \"Re-phrased, unambiguous statement conforming to ISO 29148\",\n"
            "  \"clarification_questions\": [\"Targeted question to ask the stakeholder\"]\n"
            "}"
        )

        user_content = (
            f"Requirement: \"{statement}\"\n\n"
            f"=== CONTEXT ===\n{evidence[:800]}\n\n"
            "Evaluate completeness, ambiguity, testability, and suggest targeted clarification questions."
        )

        fallback = {
            "quality_score": det["quality_score"],
            "ambiguity_findings": det["quality_warnings"],
            "incompleteness_findings": det["missing_parameters"],
            "testability_assessment": det["testability"],
            "suggested_correction": statement,
            "clarification_questions": det["clarification_questions"] or [
                "Are there specific role permissions or exception workflows required?"
            ]
        }

        result = await llm_service.generate_json(
            prompt=user_content,
            system_prompt=system,
            expected_keys=["quality_score", "clarification_questions"],
            fallback=fallback,
            max_tokens=280
        )

        all_clarifications = list(dict.fromkeys(det["clarification_questions"] + result.get("clarification_questions", [])))
        all_warnings = list(dict.fromkeys(det["quality_warnings"] + result.get("ambiguity_findings", []) + result.get("incompleteness_findings", [])))

        return {
            "quality_score": result.get("quality_score", det["quality_score"]),
            "testability": result.get("testability_assessment", det["testability"]),
            "ambiguity_status": det["ambiguity_status"],
            "quality_warnings": all_warnings,
            "missing_parameters": det["missing_parameters"],
            "clarification_questions": all_clarifications,
            "suggested_correction": result.get("suggested_correction", statement)
        }
