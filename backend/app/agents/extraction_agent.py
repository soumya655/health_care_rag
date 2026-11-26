import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from app.services.llm_service import llm_service
from app.rag.retriever import retriever
from app.agents.quality_agent import QualityValidationAgent
from app.utils.confidence import calculate_confidence

logger = logging.getLogger(__name__)

CANONICAL_CATEGORIES = [
    "Functional",
    "Security",
    "Privacy",
    "Non-Functional",
    "Interface & Interoperability",
    "Regulatory & Compliance",
]

CATEGORY_PREFIX_MAP = {
    "Functional": "FR",
    "Security": "SEC",
    "Privacy": "PR",
    "Non-Functional": "NFR",
    "Interface & Interoperability": "IR",
    "Regulatory & Compliance": "CR",
}

CATEGORY_ALIASES = {
    "functional": "Functional",
    "fr": "Functional",
    "security": "Security",
    "sec": "Security",
    "privacy": "Privacy",
    "pr": "Privacy",
    "non-functional": "Non-Functional",
    "nonfunctional": "Non-Functional",
    "nfr": "Non-Functional",
    "performance": "Non-Functional",
    "availability": "Non-Functional",
    "usability": "Non-Functional",
    "accessibility": "Non-Functional",
    "reliability": "Non-Functional",
    "scalability": "Non-Functional",
    "interface": "Interface & Interoperability",
    "interoperability": "Interface & Interoperability",
    "interface and interoperability": "Interface & Interoperability",
    "interface & interoperability": "Interface & Interoperability",
    "ir": "Interface & Interoperability",
    "integration": "Interface & Interoperability",
    "regulatory": "Regulatory & Compliance",
    "compliance": "Regulatory & Compliance",
    "regulatory and compliance": "Regulatory & Compliance",
    "regulatory & compliance": "Regulatory & Compliance",
    "regulatory/compliance": "Regulatory & Compliance",
    "cr": "Regulatory & Compliance",
}


def normalize_category(raw_cat: str, statement: str = "") -> str:
    """Map LLM category output into one of the 6 canonical requirement categories, correcting obvious misclassifications."""
    s = statement.lower()

    # Guard against common misclassifications regardless of LLM tag
    if any(k in s for k in ["intermittent network", "connectivity", "delayed measurement", "usability", "response time", "latency", "uptime", "availability", "concurrently", "scalability", "backup", "recovery", "session timeout"]):
        return "Non-Functional"
    if any(k in s for k in ["compatible wearable", "unsupported device", "incompatible device", "measurement format", "device interface", "hl7", "fhir", "api", "external system"]):
        return "Interface & Interoperability"
    if any(k in s for k in ["consent", "privacy", "disclosure", "retention", "authorized purpose"]):
        return "Privacy"
    if any(k in s for k in ["authentic", "rbac", "role-based", "access control", "break-glass", "encrypt", "unauthorized", "audit log", "audit event", "during transmission", "in transit"]):
        return "Security"
    if any(k in s for k in ["jurisdiction", "applicable regulation", "regulatory obligation", "medical-device", "clinical decision-support obligation", "hipaa", "fda", "iec 62304"]):
        return "Regulatory & Compliance"

    if raw_cat:
        key = raw_cat.strip().lower()
        if key in CATEGORY_ALIASES:
            return CATEGORY_ALIASES[key]
        for alias, canon in CATEGORY_ALIASES.items():
            if alias in key:
                return canon

    return "Functional"


def _token_set(text: str) -> set:
    stop = {"the", "system", "shall", "must", "should", "to", "and", "or", "for", "of", "in", "a", "an", "with", "their", "be", "is", "are", "that", "from", "by"}
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    return words - stop


def _is_duplicate(statement: str, existing_statements: List[str], threshold: float = 0.68) -> bool:
    t1 = _token_set(statement)
    if not t1:
        return True
    for ex in existing_statements:
        t2 = _token_set(ex)
        if not t2:
            continue
        inter = len(t1 & t2)
        union = len(t1 | t2)
        if union > 0 and (inter / union) >= threshold:
            return True
    return False


def _segment_use_case(text: str, max_chars: int = 750) -> List[str]:
    """
    Group paragraphs into coherent semantic segments so Qwen2.5:3b can extract
    every atomic requirement cleanly without hitting output token truncation.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", text.strip()) if p.strip()]
    if len(paragraphs) <= 1 and len(text) <= max_chars:
        return [text.strip()]

    if len(paragraphs) == 1 and len(text) > max_chars:
        paragraphs = [s.strip() for s in re.split(r"(?<=[.!?])\s+", paragraphs[0]) if s.strip()]

    segments: List[str] = []
    buf: List[str] = []
    buf_len = 0
    for para in paragraphs:
        if buf and buf_len + len(para) > max_chars:
            segments.append("\n\n".join(buf))
            buf = [para]
            buf_len = len(para)
        else:
            buf.append(para)
            buf_len += len(para) + 2
    if buf:
        segments.append("\n\n".join(buf))
    return segments


class ExtractionAgent:
    """
    Semantic atomic requirement decomposition engine conforming to IEEE 29148.
    Performs internal use-case analysis before decomposing into atomic, verifiable,
    traceable requirements across FR, SEC, PR, NFR, IR, and CR categories with
    origin tracking (Explicit, Implied, Recommended, Conditional) and 10-point QA.
    """

    ACTOR_CATALOG = [
        ("healthcare professional", "Healthcare Professional"),
        ("clinical staff", "Clinical Staff"),
        ("inventory manager", "Inventory Manager"),
        ("system administrator", "System Administrator"),
        ("compliance officer", "Compliance Officer"),
        ("lab technician", "Lab Technician"),
        ("receptionist", "Receptionist"),
        ("pharmacist", "Pharmacist"),
        ("physician", "Physician"),
        ("doctor", "Doctor"),
        ("nurse", "Nurse"),
        ("patient", "Patient"),
        ("administrator", "Administrator"),
        ("care team", "Care Team"),
        ("staff", "Staff"),
    ]

    @classmethod
    def _extract_actors(cls, text: str) -> List[str]:
        """Identify human actors/roles explicitly mentioned in the use case text (longest match first)."""
        lower = text.lower()
        found: List[str] = []
        for pattern, label in cls.ACTOR_CATALOG:
            if re.search(r"\b" + re.escape(pattern) + r"s?\b", lower):
                # Avoid adding generic 'Administrator' if 'System Administrator' already added
                if label == "Administrator" and "System Administrator" in found:
                    continue
                if label not in found:
                    found.append(label)
        return found or ["Authorized User"]

    @classmethod
    def _analyze_use_case_context(cls, text: str) -> Dict[str, Any]:
        """
        Internal pre-extraction use-case analysis:
        1. Primary purpose
        2. Actors & stated responsibilities
        3. Data entering, stored, and leaving
        4. Operational workflows
        5. Exceptional conditions & failure scenarios
        6. External devices & systems
        7. Uncertainties, assumptions, and project/process constraints (e.g., pilot/prototype)
        """
        lower = text.lower()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
        actors = cls._extract_actors(text)

        actor_responsibilities: Dict[str, List[str]] = {a: [] for a in actors}
        for sent in sentences:
            s_low = sent.lower()
            for pattern, label in cls.ACTOR_CATALOG:
                if label in actor_responsibilities and re.search(r"\b" + re.escape(pattern) + r"s?\b", s_low):
                    actor_responsibilities[label].append(sent)

        external_devices: List[str] = []
        for kw, desc in [
            ("wearable", "Wearable monitoring devices"),
            ("monitoring device", "Connected patient monitoring devices"),
            ("sensor", "External physiological sensors"),
            ("ehr", "Hospital EHR system"),
            ("hl7", "HL7/FHIR clinical exchange"),
            ("mobile application", "Patient mobile application"),
            ("sms", "SMS/Email notification gateway"),
            ("dashboard", "Clinician monitoring dashboard"),
        ]:
            if kw in lower and desc not in external_devices:
                external_devices.append(desc)

        exceptional_conditions: List[str] = []
        for kw, desc in [
            ("intermittent", "Intermittent network connectivity"),
            ("delay", "Delayed measurement transmission"),
            ("inconsistent", "Inconsistent, missing, or malformed device data"),
            ("compatibility", "Device compatibility issues"),
            ("threshold", "Measurements crossing configurable thresholds"),
            ("walk-in", "Walk-in queue overflow / rescheduling"),
            ("emergency", "Emergency break-glass access"),
        ]:
            if kw in lower and desc not in exceptional_conditions:
                exceptional_conditions.append(desc)

        project_constraints: List[str] = []
        for sent in sentences:
            s_low = sent.lower()
            if any(k in s_low for k in ["prototype", "pilot", "architecture may change", "expanding to a larger"]):
                project_constraints.append(sent)

        uncertainties: List[str] = []
        for sent in sentences:
            s_low = sent.lower()
            if any(k in s_low for k in ["uncertain", "unknown", "which wearable", "how reliably", "how monitoring thresholds", "may change"]):
                uncertainties.append(sent)

        _neg_words = {"no", "not", "without", "exclude", "excluded", "excludes", "doesn't", "does", "never", "none", "except", "excluding"}

        def _positively_present(kw: str) -> bool:
            for m in re.finditer(re.escape(kw), lower):
                sent_start = max(lower.rfind(".", 0, m.start()), lower.rfind("\n", 0, m.start()), -1) + 1
                prefix_words = set(re.findall(r"\b\w+\b", lower[sent_start:m.start()]))
                if not (prefix_words & _neg_words):
                    return True
            return False

        handles_health_data = any(
            _positively_present(k) for k in [
                "measurement", "heart rate", "blood oxygen", "temperature", "vital",
                "medical record", "health record", "ehr", "emr", "diagnos",
                "prescription", "lab result", "clinical", "patient health", "health information",
            ]
        )

        is_remote_monitoring = any(k in lower for k in ["remote patient monitoring", "remote monitoring", "wearable", "monitoring device"])
        is_feedback_system = any(k in lower for k in ["feedback", "complaint", "service improvement", "survey"])

        return {
            "actors": actors,
            "actor_responsibilities": actor_responsibilities,
            "external_devices": external_devices,
            "exceptional_conditions": exceptional_conditions,
            "project_constraints": project_constraints,
            "uncertainties": uncertainties,
            "handles_health_data": handles_health_data,
            "is_remote_monitoring": is_remote_monitoring,
            "is_feedback_system": is_feedback_system,
            "has_user_accounts": any(k in lower for k in ["login", "log in", "register", "portal", "dashboard", "mobile application", "role-based", "patient", "doctor", "professional"]),
        }

    @classmethod
    def _build_specific_ac(cls, title: str, statement: str, actor: str, category: str) -> List[str]:
        """
        Generate observable, testable Given-When-Then acceptance criteria tailored to the
        requirement obligation, avoiding generic template repetition or irrelevant audit criteria.
        """
        clean_stmt = re.sub(r"^the system shall\s+", "", statement.strip(), flags=re.IGNORECASE).rstrip(".")
        s_low = clean_stmt.lower()
        actor_label = actor or "authorized user"

        # Specific observable patterns (not tied to one project)
        if "intermittent" in s_low or "offline" in s_low or "connectivity" in s_low:
            return [
                "Given network connectivity is unavailable after a measurement is accepted for transmission, "
                "When connectivity is later restored, "
                "Then the system SHALL retain the queued measurement, synchronize it to the server, and avoid marking unsent data as received."
            ]
        if "delay" in s_low and ("measurement" in s_low or "timestamp" in s_low):
            return [
                "Given a measurement arrives after its capture time due to transmission delay, "
                "When the system ingests and displays the measurement, "
                "Then the system SHALL preserve the original capture timestamp and visually distinguish delayed records from newly received measurements."
            ]
        if any(k in s_low for k in ["malformed", "invalid", "incomplete", "inconsistent"]):
            return [
                "Given a connected source submits a measurement missing required fields or containing out-of-format values, "
                "When the system validates the incoming payload, "
                "Then the system SHALL flag or reject the invalid record and log an ingestion error rather than storing it as valid."
            ]
        if "incompatible" in s_low or "unsupported device" in s_low:
            return [
                "Given a user attempts to pair or send data from an unsupported device model or format, "
                "When the system checks compatibility against the supported device list, "
                "Then the system SHALL reject incompatible payloads and display a clear unsupported-device notice."
            ]
        if "connection status" in s_low:
            return [
                f"Given a {actor_label} has a registered monitoring device, "
                f"When viewing the device status screen while the device connects or disconnects, "
                f"Then the system SHALL display the current connection state (connected/disconnected) and last-seen timestamp."
            ]
        if "threshold" in s_low and any(k in s_low for k in ["notif", "alert"]):
            return [
                "Given a monitoring threshold is configured for a patient or group, "
                "When an incoming valid measurement crosses the configured upper or lower bound, "
                "Then the system SHALL generate an alert notification to authorized healthcare professionals; "
                "values within bounds SHALL NOT trigger a threshold alert."
            ]
        if "threshold" in s_low and any(k in s_low for k in ["configur", "set", "defin"]):
            return [
                f"Given an authorized {actor_label} selects an approved threshold policy or patient scope, "
                f"When submitting valid upper and lower threshold values, "
                f"Then the system SHALL persist the configuration and reject invalid ranges (e.g., lower >= upper)."
            ]
        if "trend" in s_low or "historical" in s_low:
            return [
                f"Given an authorized {actor_label} opens a patient's monitoring view with recorded history, "
                f"When selecting a date range, "
                f"Then the system SHALL render chronological measurement trends ordered by capture timestamp."
            ]
        if "during transmission" in s_low or "in transit" in s_low or "encrypt" in s_low:
            return [
                "Given data is transmitted between client/device endpoints and backend services, "
                "When network traffic is inspected, "
                "Then unencrypted plaintext transmission SHALL be rejected and only approved secure transport protocols accepted."
            ]
        if category == "Security":
            return [
                f"Given a {actor_label} attempts to access protected functionality, "
                f"When valid credentials and authorized role permissions are verified, "
                f"Then access SHALL be granted; unauthorized or unauthenticated requests SHALL be denied (HTTP 401/403)."
            ]
        if category == "Privacy":
            return [
                "Given personal health or patient records are stored or shared, "
                "When a data access or disclosure workflow runs, "
                "Then the system SHALL enforce the defined authorized purpose and privacy policy; disclosures outside scope SHALL be blocked."
            ]
        if category == "Regulatory & Compliance":
            return [
                "Given the deployment jurisdiction and intended clinical purpose are reviewed with compliance stakeholders, "
                "When the compliance checklist is audited prior to release, "
                "Then applicable legal and medical-device obligations SHALL be documented with signed stakeholder confirmation."
            ]
        if category == "Non-Functional":
            return [
                f"Given the system operates under expected operational conditions, "
                f"When evaluating '{title}', "
                f"Then the system SHALL {clean_stmt}, verified against stakeholder-approved thresholds."
            ]

        # General Functional fallback with concrete action/outcome
        return [
            f"Given a {actor_label} has valid input required for '{title}', "
            f"When submitting the action, "
            f"Then the system SHALL {clean_stmt} and reflect the updated state."
        ]

    @classmethod
    def _ensure_negative_ac(cls, ac_list: List[str], title: str, statement: str, actor: str, category: str) -> List[str]:
        """
        Ensure Security items include negative/unauthorized checks without polluting unrelated
        CR/PR/pilot requirements with irrelevant audit-event boilerplate.
        """
        if category != "Security":
            return ac_list
        joined = " ".join(ac_list).lower()
        if any(k in joined for k in ["unauthorized", "without", "deny", "reject", "block", "invalid", "401", "403", "unauthenticated", "plaintext"]):
            return ac_list
        return ac_list + [
            f"Given an unauthenticated or unauthorized user attempts '{title}', "
            f"When the request is received, "
            f"Then the system SHALL deny access without exposing protected patient data."
        ]

    @classmethod
    def _is_generic_ac(cls, ac_list: Any) -> bool:
        if not isinstance(ac_list, list) or not ac_list:
            return True
        joined = " ".join(str(x) for x in ac_list).lower()
        return (
            "when performing action, then system succeeds" in joined
            or "when executing '" in joined
            or len(joined.strip()) < 30
        )

    @classmethod
    async def _extract_segment(
        cls,
        segment_text: str,
        rag_topics: str,
        stakeholder_role: str,
        is_short_input: bool,
        use_case_analysis: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Run atomic semantic extraction guided by the internal use-case analysis."""
        detected_actors = use_case_analysis.get("actors", [stakeholder_role])
        actor_hint = f"Valid actors in this use case: {', '.join(detected_actors)}. Assign the exact actor who performs or receives the capability."
        ext_devices = use_case_analysis.get("external_devices", [])
        dev_hint = f"External devices/interfaces: {', '.join(ext_devices)}." if ext_devices else ""

        granularity_hint = (
            "Extract ONLY the atomic requirements directly implied by this short input (typically 1-5 items; do NOT invent extras)."
            if is_short_input
            else (
                "Split EVERY distinct action, role capability, non-functional quality, and device interface into its own atomic requirement. "
                "Do NOT put prototype/pilot project lifecycle activities into Regulatory & Compliance. "
                "Do NOT use absolute words like 'always', 'guarantee', or 'regardless'. "
                "Do NOT invent HL7 FHIR, Bluetooth, or numeric SLAs/latencies not stated in the input."
            )
        )

        system_prompt = (
            "You are an ISO/IEC/IEEE 29148 Healthcare Requirements Engineer.\n"
            f"{granularity_hint}\n"
            f"{actor_hint} {dev_hint}\n"
            "Rules:\n"
            "- Atomic: 1 testable obligation per item. Statement starts with 'The system SHALL ...'.\n"
            "- category MUST be one of: 'Functional', 'Security', 'Privacy', 'Non-Functional', 'Interface & Interoperability', 'Regulatory & Compliance'.\n"
            "- origin MUST be one of: 'Explicit', 'Implied', 'Recommended', 'Conditional'.\n"
            "- Classify connectivity resilience, delayed data handling, usability, scalability, and latency as 'Non-Functional'.\n"
            "- Classify wearable/device communication, supported data formats, and external APIs as 'Interface & Interoperability'.\n"
            "- Classify authentication, RBAC, and data-in-transit protection as 'Security'; data retention, purpose limitation, disclosure, and consent as 'Privacy'.\n"
            "- ac: 1 observable 'Given ..., When ..., Then ...' test criterion (never just repeat the requirement).\n"
            "Return JSON: {\"requirements\":[{\"title\":\"...\",\"statement\":\"The system SHALL ...\",\"category\":\"...\",\"origin\":\"Explicit|Implied|Recommended|Conditional\",\"actor\":\"...\",\"priority\":\"High|Medium|Low\",\"rationale\":\"...\",\"source_statement\":\"...\",\"ac\":\"Given ..., When ..., Then ...\"}]}"
        )

        prompt = (
            f"Primary Stakeholder: {stakeholder_role} | KB Topics: {rag_topics}\n"
            f"Use Case Segment:\n{segment_text}\n"
            "Extract atomic requirements JSON:"
        )

        clauses = [c.strip() for c in re.split(r"(?<=[.!?])\s+", segment_text) if len(c.strip()) > 12]
        clause_fallback = {
            "requirements": [
                {
                    "title": f"Requirement {i}",
                    "statement": f"The system SHALL support: {c.rstrip('.')}.",
                    "category": normalize_category("", c),
                    "origin": "Explicit",
                    "actor": stakeholder_role,
                    "priority": "High",
                    "rationale": "Extracted directly from stakeholder use-case description.",
                    "source_statement": c,
                    "ac": cls._build_specific_ac(f"Requirement {i}", c, stakeholder_role, normalize_category("", c))[0],
                }
                for i, c in enumerate(clauses[:6], 1)
                if not any(k in c.lower() for k in ["prototype", "pilot", "architecture may change"])
            ]
        }

        res = await llm_service.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            expected_keys=["requirements"],
            fallback=clause_fallback,
            max_tokens=720,
            retries=1,
        )

        if isinstance(res, dict) and isinstance(res.get("requirements"), list):
            return res["requirements"]
        if isinstance(res, list):
            return res
        return clause_fallback["requirements"]

    @classmethod
    def _reconcile_actor(cls, stmt: str, raw_actor: str, use_case_analysis: Dict[str, Any], default_role: str) -> str:
        """Validate actor against the internal use-case actor responsibility map."""
        s_low = stmt.lower()
        actors = use_case_analysis.get("actors", [])
        resp_map = use_case_analysis.get("actor_responsibilities", {})

        # Explicit actor mentioned inside the statement itself takes precedence
        for pattern, label in cls.ACTOR_CATALOG:
            if re.search(r"\b" + re.escape(pattern) + r"s?\b", s_low):
                return label

        # Check which actor's stated responsibility sentences overlap best with this statement
        if resp_map:
            t_stmt = _token_set(stmt)
            best_actor = None
            best_overlap = 0
            for actor_name, sents in resp_map.items():
                for sent in sents:
                    overlap = len(t_stmt & _token_set(sent))
                    if overlap > best_overlap:
                        best_overlap = overlap
                        best_actor = actor_name
            if best_actor and best_overlap >= 2:
                return best_actor

        actor = (raw_actor or "").strip()
        if actor and (not actors or any(a.lower() in actor.lower() or actor.lower() in a.lower() for a in actors)):
            return actor
        return actors[0] if actors else default_role

    @classmethod
    def _derive_context_grounded_requirements(
        cls,
        use_case_analysis: Dict[str, Any],
        existing_reqs: List[Dict[str, Any]],
        existing_statements: List[str],
        source_document: str,
    ) -> List[Dict[str, Any]]:
        """
        Derive missing Implied / Recommended / Conditional requirements ONLY when
        justified by the internal use-case analysis (never inventing unsupported scope).
        """
        derived: List[Dict[str, Any]] = []
        all_text = " ".join(r["statement"].lower() for r in existing_reqs)
        cats_present = {r["category"] for r in existing_reqs}
        actors = use_case_analysis.get("actors", ["Authorized User"])
        actors_str = " and ".join(actors[:2])

        def add_candidate(
            title: str,
            stmt: str,
            category: str,
            origin: str,
            actor: str,
            priority: str,
            rationale: str,
            source_stmt: str,
            assumptions: Optional[List[str]] = None,
            ambiguity_status_override: Optional[str] = None,
            extra_clarifications: Optional[List[str]] = None,
        ) -> None:
            if _is_duplicate(stmt, existing_statements, threshold=0.62):
                return
            existing_statements.append(stmt)
            derived.append({
                "title": title,
                "statement": stmt,
                "category": category,
                "origin": origin,
                "actor": actor,
                "priority": priority,
                "rationale": rationale,
                "source_statement": source_stmt,
                "assumptions": assumptions or [],
                "ambiguity_status_override": ambiguity_status_override,
                "extra_clarifications": extra_clarifications or [],
            })

        # 1. Interface & Interoperability (when external devices/wearables exist)
        if use_case_analysis.get("external_devices") and any(
            k in " ".join(use_case_analysis["external_devices"]).lower() for k in ["wearable", "monitoring device", "sensor"]
        ):
            if "compatible" not in all_text and "supported wearable" not in all_text:
                add_candidate(
                    title="Supported Wearable Device Compatibility Scope",
                    stmt="The system SHALL integrate with a stakeholder-approved list of compatible wearable monitoring devices.",
                    category="Interface & Interoperability",
                    origin="Explicit",
                    actor="System",
                    priority="High",
                    rationale="Use case notes uncertainty about which wearable devices will be supported; scope must be bounded to be verifiable.",
                    source_stmt="The organization is uncertain about which wearable devices will be supported.",
                    assumptions=["Exact supported wearable models must be confirmed before integration testing."],
                    extra_clarifications=["Which wearable device models and communication interfaces must be supported in Phase 1?"],
                )
            if "format" not in all_text and "unit" not in all_text:
                add_candidate(
                    title="Measurement Payload Format and Unit Specification",
                    stmt="The system SHALL validate incoming device measurements against documented payload schemas and measurement units.",
                    category="Interface & Interoperability",
                    origin="Implied",
                    actor="System",
                    priority="High",
                    rationale="Reliable ingestion from wearable devices requires defined formats and units without assuming specific protocols like HL7 FHIR.",
                    source_stmt="Implied from wearable measurement collection and inconsistent device data.",
                )
            if "unsupported device" not in all_text and "incompatible" not in all_text:
                add_candidate(
                    title="Incompatible Device and Payload Handling",
                    stmt="The system SHALL detect unsupported device types or incompatible measurement formats and report an integration error without storing corrupt records.",
                    category="Interface & Interoperability",
                    origin="Implied",
                    actor="System",
                    priority="Medium",
                    rationale="Directly addresses device compatibility issues described in the use case.",
                    source_stmt="The system must handle inconsistent device data and device compatibility issues.",
                )

        # 2. Observable NFRs for connectivity, delayed data, and invalid data
        exc_joined = " ".join(use_case_analysis.get("exceptional_conditions", [])).lower()
        if "intermittent" in exc_joined and "retain" not in all_text and "queue" not in all_text:
            add_candidate(
                title="Offline Measurement Buffering and Synchronization",
                stmt="The system SHALL retain accepted measurements during intermittent network outages and synchronize them once connectivity is restored without silently dropping records.",
                category="Non-Functional",
                origin="Explicit",
                actor="System",
                priority="High",
                rationale="Replaces vague 'handle intermittent connectivity' with observable buffering and synchronization behavior.",
                source_stmt="The system must handle intermittent network connectivity and delays in measurement transmission.",
                extra_clarifications=["How long (or how many records) must measurements be retained locally during network outages?"],
            )
        if "delay" in exc_joined and "distinguish" not in all_text and "delayed" not in all_text:
            add_candidate(
                title="Delayed Measurement Identification and Timestamping",
                stmt="The system SHALL preserve original capture timestamps and distinguish delayed measurements from newly received measurements.",
                category="Non-Functional",
                origin="Implied",
                actor="System",
                priority="High",
                rationale="Clinicians reviewing trends and alerts must know whether a reading reflects current patient status or a delayed transmission.",
                source_stmt="The system must handle delays in measurement transmission.",
            )
        if "inconsistent" in exc_joined and not any(k in all_text for k in ["malformed", "invalid", "incomplete"]):
            add_candidate(
                title="Invalid and Incomplete Measurement Flagging",
                stmt="The system SHALL identify missing, malformed, or incomplete measurement records and flag them rather than treating them as valid readings.",
                category="Non-Functional",
                origin="Explicit",
                actor="System",
                priority="High",
                rationale="Sensor/transmission errors cannot be 'guaranteed' away; the system must detect and isolate invalid data.",
                source_stmt="The system must handle inconsistent device data.",
            )

        # 3. Security requirements (proportionate, when health data or user accounts exist)
        if use_case_analysis.get("handles_health_data") or use_case_analysis.get("has_user_accounts"):
            if "Security" not in cats_present or "authentic" not in all_text:
                add_candidate(
                    title="User Authentication for Protected Access",
                    stmt=f"The system SHALL authenticate {actors_str} before granting access to protected health data or monitoring functions.",
                    category="Security",
                    origin="Implied",
                    actor=actors_str,
                    priority="High",
                    rationale="Patient and clinician interfaces exposing health measurements require authenticated access.",
                    source_stmt="Implied from patient and healthcare professional interfaces accessing patient health data.",
                )
            if "role-based" not in all_text and "rbac" not in all_text and "authorized" not in all_text:
                add_candidate(
                    title="Role-Based Access Control for Patient Records",
                    stmt="The system SHALL restrict access to patient measurements and configuration actions according to user roles and authorized patient-provider relationships.",
                    category="Security",
                    origin="Implied",
                    actor="System",
                    priority="High",
                    rationale="Prevents patients or unauthorized staff from viewing other patients' measurements.",
                    source_stmt="Implied from distinct patient and healthcare professional roles.",
                )
            if use_case_analysis.get("external_devices") and "transmission" not in all_text and "in transit" not in all_text:
                add_candidate(
                    title="Protection of Measurement Data in Transit",
                    stmt="The system SHALL protect measurement data during transmission between connected devices, client applications, and backend services.",
                    category="Security",
                    origin="Implied",
                    actor="System",
                    priority="High",
                    rationale="Remote monitoring transmits sensitive patient measurements over external networks.",
                    source_stmt="Implied from remote transmission of patient measurements.",
                )

        # 4. Privacy requirements (when health data is handled)
        if use_case_analysis.get("handles_health_data"):
            if "Privacy" not in cats_present:
                add_candidate(
                    title="Authorized-Purpose Access and Retention Policy",
                    stmt="The system SHALL limit patient measurement access to authorized monitoring purposes and enforce a stakeholder-approved data retention and deletion policy.",
                    category="Privacy",
                    origin="Implied",
                    actor="System",
                    priority="High",
                    rationale="Personal health measurements require explicit purpose limitation and lifecycle retention rules.",
                    source_stmt="Implied from collection and storage of patient health measurements.",
                    extra_clarifications=["What data retention period and deletion policy apply to patient measurement records?"],
                )
                add_candidate(
                    title="Patient Consent and Data-Sharing Disclosure",
                    stmt="The system SHALL present patient-facing data-sharing disclosures and support consent/withdrawal workflows where required by the deployment jurisdiction.",
                    category="Privacy",
                    origin="Conditional",
                    actor="Patient",
                    priority="Medium",
                    rationale="Consent rules depend on deployment jurisdiction and organizational policy; do not assume a single legal model.",
                    source_stmt="Conditional on deployment jurisdiction and organizational privacy policy.",
                    ambiguity_status_override="Jurisdiction Unconfirmed",
                )

        # 5. Conditional Compliance requirements (when health data exists and jurisdiction/SaMD status is unconfirmed)
        if use_case_analysis.get("handles_health_data") and "Regulatory & Compliance" not in cats_present:
            add_candidate(
                title="Jurisdiction and Data Protection Regulatory Determination",
                stmt="The system SHALL comply with applicable healthcare data protection regulations once the deployment jurisdiction and organizational status are confirmed.",
                category="Regulatory & Compliance",
                origin="Conditional",
                actor="Compliance Officer",
                priority="High",
                rationale="Jurisdiction is not specified in the use case; HIPAA, GDPR, or local regulations cannot be assumed automatically.",
                source_stmt="Conditional: deployment jurisdiction and covered-entity status not specified in use case.",
                ambiguity_status_override="Jurisdiction Unconfirmed",
                extra_clarifications=["Which deployment jurisdiction and healthcare data protection regulations (e.g., HIPAA, GDPR) govern this system?"],
            )
            if use_case_analysis.get("is_remote_monitoring"):
                add_candidate(
                    title="Medical-Device and Clinical Alert Regulatory Classification",
                    stmt="The organization SHALL determine whether remote physiological monitoring and threshold alerting classify the software as a regulated medical device in the target jurisdiction.",
                    category="Regulatory & Compliance",
                    origin="Conditional",
                    actor="Compliance Officer",
                    priority="High",
                    rationale="Remote physiological monitoring with clinical alerts may fall under SaMD/FDA/MDR rules depending on intended clinical use.",
                    source_stmt="Conditional on intended clinical purpose of threshold alerts and remote monitoring.",
                    ambiguity_status_override="Jurisdiction Unconfirmed",
                    extra_clarifications=["Is the system intended for diagnostic/clinical decision-making or informational monitoring only?"],
                )

        return derived

    @classmethod
    async def decompose_use_case(
        cls,
        use_case_text: str,
        stakeholder_role: str = "Doctor",
        source_document: str = "Use Case Input"
    ) -> Dict[str, Any]:
        """
        Context-aware semantic decomposition pipeline:
        1. Internal use-case analysis (purpose, actors, data flows, devices, failures, uncertainties, project constraints).
        2. Context-guided RAG retrieval.
        3. Atomic extraction via Qwen2.5:3b.
        4. Context-grounded gap-fill for missing IR / SEC / PR / NFR / CR (never inventing unsupported scope).
        5. Per-requirement ChromaDB RAG grounding, origin classification, observable AC, and 10-point quality audit.
        6. Coverage & omission analysis + prioritized Blocking/Non-blocking/Recommendation clarifications.
        """
        cleaned_text = use_case_text.strip()
        is_short = len(cleaned_text) <= 450 and cleaned_text.count(".") <= 2
        use_case_analysis = cls._analyze_use_case_context(cleaned_text)
        segments = _segment_use_case(cleaned_text, max_chars=750)

        overview_rag = retriever.retrieve_evidence(query=cleaned_text[:600], top_k=5)
        rag_topics = ", ".join(dict.fromkeys(c.get("title", "") for c in overview_rag["citations"][:4])) or "Healthcare Requirements"

        raw_items: List[Dict[str, Any]] = []
        for seg in segments:
            seg_items = await cls._extract_segment(
                segment_text=seg,
                rag_topics=rag_topics,
                stakeholder_role=stakeholder_role,
                is_short_input=is_short,
                use_case_analysis=use_case_analysis,
            )
            raw_items.extend(seg_items)

        dedup_statements: List[str] = []
        normalized_items: List[Dict[str, Any]] = []

        # First pass: normalize LLM items, filter out lifecycle/pilot statements misclassified as CR
        for item in raw_items:
            if not isinstance(item, dict):
                continue
            stmt = str(item.get("statement", "")).strip()
            if not stmt or len(stmt) < 12:
                continue
            if not re.search(r"\b(SHALL|MUST|SHOULD|MAY)\b", stmt):
                stmt = f"The system SHALL {stmt[0].lower() + stmt[1:]}" if len(stmt) > 1 else stmt
            if not stmt.endswith("."):
                stmt += "."

            s_low = stmt.lower()
            # Filter out pure project lifecycle/pilot process activities so they stay in project_constraints
            if any(k in s_low for k in ["use prototypes", "pilot deployment", "adapt architecture based on pilot", "adapt the architecture"]):
                if stmt not in use_case_analysis["project_constraints"]:
                    use_case_analysis["project_constraints"].append(stmt)
                continue

            if _is_duplicate(stmt, dedup_statements):
                continue
            dedup_statements.append(stmt)

            category = normalize_category(str(item.get("category", "")), stmt)
            actor = cls._reconcile_actor(stmt, str(item.get("actor") or ""), use_case_analysis, stakeholder_role)
            origin = str(item.get("origin", "Explicit")).strip().capitalize()
            if origin not in ("Explicit", "Implied", "Recommended", "Conditional"):
                origin = "Conditional" if category == "Regulatory & Compliance" else "Explicit"

            normalized_items.append({
                "title": str(item.get("title") or stmt[:55]).strip(),
                "statement": stmt,
                "category": category,
                "origin": origin,
                "actor": actor,
                "priority": str(item.get("priority", "High")).capitalize(),
                "rationale": str(item.get("rationale") or "").strip() or f"Derived from {actor} workflow in {source_document}.",
                "source_statement": str(item.get("source_statement") or "").strip() or cls._match_best_source_sentence(stmt, cleaned_text),
                "raw_ac": item.get("acceptance_criteria") or item.get("ac"),
                "verification_method": str(item.get("verification_method", "")).capitalize(),
                "assumptions": item.get("assumptions") if isinstance(item.get("assumptions"), list) else [],
                "ambiguity_status_override": None,
                "extra_clarifications": [],
            })

        # Second pass: fill genuinely missing IR / SEC / PR / NFR / CR grounded in use_case_analysis
        if not is_short:
            gap_items = cls._derive_context_grounded_requirements(
                use_case_analysis=use_case_analysis,
                existing_reqs=normalized_items,
                existing_statements=dedup_statements,
                source_document=source_document,
            )
            normalized_items.extend(gap_items)

        # Third pass: enrich with RAG evidence, observable AC, and 10-point quality validation
        enriched_reqs: List[Dict[str, Any]] = []
        category_counters: Dict[str, int] = {cat: 0 for cat in CANONICAL_CATEGORIES}
        all_classified_clarifications: List[Dict[str, str]] = []

        for item in normalized_items:
            stmt = item["statement"]
            category = item["category"]
            actor = item["actor"]
            title = item["title"]
            source_stmt = item["source_statement"]
            origin = item["origin"]

            priority = item["priority"]
            if priority not in ("Critical", "High", "Medium", "Low"):
                priority = "High" if category in ("Security", "Privacy", "Regulatory & Compliance") else "Medium"

            verif_method = item.get("verification_method", "")
            if verif_method not in ("Test", "Inspection", "Demonstration", "Analysis"):
                verif_method = "Inspection" if category == "Regulatory & Compliance" else "Test"

            raw_ac = item.get("raw_ac")
            if isinstance(raw_ac, str) and raw_ac.strip():
                ac = [raw_ac.strip()]
            elif isinstance(raw_ac, list):
                ac = [str(x).strip() for x in raw_ac if str(x).strip()]
            else:
                ac = []

            if cls._is_generic_ac(ac):
                ac = cls._build_specific_ac(title, stmt, actor, category)
            else:
                ac = cls._ensure_negative_ac(ac, title, stmt, actor, category)

            req_rag = retriever.retrieve_for_requirement(
                statement=stmt,
                req_category=category,
                source_statement=source_stmt,
                top_k=2,
            )
            supporting_evidence = req_rag["supporting_evidence"]

            prelim_req = {
                "title": title,
                "statement": stmt,
                "category": category,
                "origin": origin,
                "source_stakeholder": actor,
                "source_statement": source_stmt,
                "acceptance_criteria": ac,
                "supporting_evidence": supporting_evidence,
                "assumptions": item.get("assumptions", []),
                "ambiguity_status": item.get("ambiguity_status_override") or "Clear",
            }
            qa10 = QualityValidationAgent.evaluate_requirement_10point(
                req=prelim_req,
                use_case_analysis=use_case_analysis,
                duplicate_detected=False,
            )
            det_qual = qa10["deterministic_quality"]

            conf_breakdown = calculate_confidence(
                retrieved_citations=supporting_evidence,
                query_length=len(stmt),
                extracted_items_count=1,
                validation_issues_count=len(qa10["failure_reasons"]),
                has_conflict=False,
            )

            # Only attach applicable_regulations for CR/Privacy/Security when genuinely supported
            regs = []
            if category in ("Regulatory & Compliance", "Privacy", "Security"):
                for ev in supporting_evidence:
                    if ev["similarity_score"] >= 0.45 and ev.get("source"):
                        label = f"{ev['title']} ({ev['source']})"
                        if label not in regs:
                            regs.append(label)

            category_counters[category] = category_counters.get(category, 0) + 1
            prefix = CATEGORY_PREFIX_MAP[category]
            req_id = f"{prefix}-{category_counters[category]:03d}"

            clarifications = list(dict.fromkeys(
                det_qual["clarification_questions"] + item.get("extra_clarifications", [])
            ))
            for cc in det_qual.get("classified_clarifications", []):
                all_classified_clarifications.append(cc)
            for eq in item.get("extra_clarifications", []):
                all_classified_clarifications.append({
                    "question": eq,
                    "severity": "Blocking" if origin == "Conditional" else "Non-blocking",
                    "reason": "Required to bound scope or regulatory applicability.",
                })

            amb_status = item.get("ambiguity_status_override") or det_qual["ambiguity_status"]

            enriched_reqs.append({
                "id": req_id,
                "title": title,
                "statement": stmt,
                "description": item["rationale"],
                "rationale": item["rationale"],
                "origin": origin,
                "category": category,
                "categories": [category],
                "priority": priority,
                "source_stakeholder": actor,
                "source_document": source_document,
                "source_statement": source_stmt,
                "assumptions": item.get("assumptions", []),
                "supporting_evidence": supporting_evidence,
                "support_type": f"{origin} | {req_rag['support_type']}",
                "evidence_confidence": conf_breakdown["overall_confidence"],
                "confidence": conf_breakdown["overall_confidence"],
                "confidence_level": conf_breakdown["confidence_level"],
                "is_sufficient_evidence": req_rag["is_sufficient"],
                "verification_method": verif_method,
                "acceptance_criteria": ac,
                "ambiguity_status": amb_status,
                "ambiguity_notes": qa10["failure_reasons"] + det_qual["missing_parameters"],
                "clarification_questions": clarifications,
                "quality_checks": qa10["quality_checks"],
                "verification_state": qa10["verification_state"],
                "applicable_regulations": regs,
                "security_controls": [],
                "privacy_controls": [],
                "risks": [],
                "verification_status": "Pending",  # NEVER auto-verified by AI
                "approval_status": "Draft",
                "reviewer_notes": "",
            })

        # Deduplicate prioritized clarifications (Blocking > Non-blocking > Recommendation)
        seen_q = set()
        prioritized_clarifications: List[Dict[str, str]] = []
        severity_order = {"Blocking": 0, "Non-blocking": 1, "Recommendation": 2}
        for cc in sorted(all_classified_clarifications, key=lambda x: severity_order.get(x["severity"], 2)):
            if cc["question"] not in seen_q:
                seen_q.add(cc["question"])
                prioritized_clarifications.append(cc)

        coverage_analysis = QualityValidationAgent.analyze_coverage_and_omissions(
            use_case_analysis=use_case_analysis,
            requirements=enriched_reqs,
        )

        counts: Dict[str, int] = {cat: 0 for cat in CANONICAL_CATEGORIES}
        for r in enriched_reqs:
            counts[r["category"]] = counts.get(r["category"], 0) + 1

        return {
            "requirements": enriched_reqs,
            "category_counts": counts,
            "overview_citations": overview_rag["citations"],
            "evidence_text": overview_rag["evidence_text"],
            "use_case_analysis": use_case_analysis,
            "coverage_analysis": coverage_analysis,
            "prioritized_clarifications": prioritized_clarifications[:10],
        }

    @classmethod
    def _match_best_source_sentence(cls, statement: str, full_text: str) -> str:
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", full_text) if s.strip()]
        if not sentences:
            return full_text[:200]
        t_stmt = _token_set(statement)
        best_sent = sentences[0]
        best_score = -1.0
        for sent in sentences:
            t_sent = _token_set(sent)
            if not t_sent:
                continue
            score = len(t_stmt & t_sent) / max(1, len(t_stmt | t_sent))
            if score > best_score:
                best_score = score
                best_sent = sent
        return best_sent

    @classmethod
    async def extract_from_text(
        cls,
        text: str,
        evidence: str = "",
        stakeholder_role: str = "Doctor",
        source_document: str = "Natural Language Prompt"
    ) -> List[Dict[str, Any]]:
        """Backwards-compatible wrapper used by /chat and /requirements/extract."""
        decomposed = await cls.decompose_use_case(
            use_case_text=text,
            stakeholder_role=stakeholder_role,
            source_document=source_document,
        )
        return decomposed["requirements"]
