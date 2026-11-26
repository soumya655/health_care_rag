import logging
from typing import List, Dict, Any, Optional
from app.rag.vector_store import vector_store

logger = logging.getLogger(__name__)


class HealthcareRetriever:
    """
    RAG Retriever combining semantic search, keyword boosting, category routing,
    and per-requirement grounded evidence assembly for local Qwen LLM.

    v2 routing strategy:
    - System-type routing takes priority (appointment/portal → Healthcare/Requirements, NOT Security).
    - Keyword-based classification uses narrow, specific keywords for Security/Compliance.
    - Default fallback: Healthcare + Requirements (NOT Security).
    - Security/Compliance only retrieved when explicitly warranted by content signals.
    """

    # Narrow keyword maps — only map to Security when security-specific terms appear
    KEYWORD_CATEGORY_MAP = {
        "security": ["rbac", "break-glass", "encryption", "mfa", "multi-factor",
                     "audit log", "tls", "ephi", "penetration", "vulnerability",
                     "threat model", "siem", "intrusion", "access control",
                     "cryptograph", "zero trust", "unauthorized", "authentication"],
        "privacy": ["privacy", "phi", "consent", "minimization", "retention",
                    "de-identification", "42 cfr", "disclosure", "anonymi", "gdpr",
                    "data subject", "right to access", "patient measurement", "patient data"],
        "compliance": ["hipaa", "hitech", "fda regulation", "samd",
                       "statutory", "45 cfr", "iec 62304", "iso 13485",
                       "regulatory mandate", "pma", "510(k)"],
        "interoperability": ["fhir", "hl7", "dicom", "smart on fhir", "interoperab",
                             "uscdi", "tefca", "mirth connect", "interface engine",
                             "api integration", "external system", "wearable", "iot",
                             "sensor", "device", "telemetry", "transmission"],
        "sdlc": ["sdlc", "agile", "devsecops", "v-model", "waterfall", "spiral",
                 "mcda", "verification", "validation"],
        "healthcare_functional": ["ehr", "emr", "cpoe", "bcma", "drug interaction",
                                  "prescription", "diagnos", "vital signs",
                                  "medication administration", "lab result",
                                  "clinical record", "patient record", "remote patient monitoring",
                                  "remote monitoring", "heart rate", "blood oxygen", "threshold"],
        "healthcare_admin": ["appointment", "schedule", "queue", "walk-in",
                             "receptionist", "patient portal", "patient registration",
                             "referral", "booking", "cancellation", "feedback",
                             "complaint", "survey", "service improvement"],
        "requirements": ["non-functional", "ambiguity", "traceability",
                         "acceptance criteria", "testable", "backup", "recovery",
                         "availability", "performance", "usability", "reliability",
                         "scalability", "latency", "uptime", "intermittent", "connectivity"],
    }

    # KB category groups to query per requirement category
    REQ_CATEGORY_TO_KB_CATEGORIES = {
        "Functional": ["Healthcare", "Requirements"],
        "Security": ["Security", "Compliance"],
        "Privacy": ["Privacy", "Compliance"],
        "Non-Functional": ["Requirements", "Healthcare"],
        "Interface & Interoperability": ["Interoperability", "Healthcare"],
        "Regulatory & Compliance": ["Compliance", "Security", "Privacy"],
    }

    # System-type keywords → KB categories (avoids defaulting admin apps to Security)
    SYSTEM_TYPE_TO_KB_CATEGORIES: Dict[str, List[str]] = {
        "remote patient monitoring": ["Healthcare", "Interoperability", "Requirements", "Security", "Privacy"],
        "remote monitoring": ["Healthcare", "Interoperability", "Requirements", "Security", "Privacy"],
        "wearable": ["Healthcare", "Interoperability", "Requirements", "Security"],
        "patient feedback": ["Healthcare", "Requirements", "Privacy"],
        "complaint": ["Healthcare", "Requirements", "Privacy"],
        "appointment": ["Healthcare", "Requirements"],
        "scheduling": ["Healthcare", "Requirements"],
        "inventory": ["Healthcare", "Requirements"],
        "portal": ["Healthcare", "Privacy", "Requirements"],
        "queue": ["Healthcare", "Requirements"],
        "registration": ["Healthcare", "Requirements"],
        "reporting": ["Healthcare", "Requirements"],
        "ehr": ["Healthcare", "Security", "Compliance", "Privacy", "Interoperability"],
        "emr": ["Healthcare", "Security", "Compliance", "Privacy", "Interoperability"],
        "clinical decision": ["Healthcare", "Requirements", "Compliance", "Security"],
        "pharmacy": ["Healthcare", "Security", "Compliance"],
        "lab": ["Healthcare", "Requirements"],
        "break-glass": ["Security", "Compliance", "Healthcare"],
        "penetration": ["Security"],
        "siem": ["Security"],
    }

    @classmethod
    def _detect_system_type(cls, query_lower: str) -> Optional[List[str]]:
        """
        Return KB category list when query clearly matches a known system type.
        Returns None to fall back to keyword classification.
        Longer/more specific keys checked first.
        """
        ordered_keys = sorted(cls.SYSTEM_TYPE_TO_KB_CATEGORIES.keys(), key=len, reverse=True)
        for system_key in ordered_keys:
            if system_key in query_lower:
                return list(cls.SYSTEM_TYPE_TO_KB_CATEGORIES[system_key])
        return None

    @classmethod
    def classify_query_categories(cls, query: str) -> List[str]:
        """
        Classify query into relevant knowledge base categories.
        Strategy (in priority order):
        1. System-type routing (e.g., appointment → Healthcare/Requirements; RPM → Healthcare/Interoperability/Requirements/Security/Privacy).
        2. Merge explicit keyword signals (narrow — only specific security/compliance/interoperability keywords).
        3. Default fallback: Healthcare + Requirements (NOT Security).
        """
        query_lower = query.lower()
        matched_categories: List[str] = []

        def add_cat(c: str) -> None:
            if c not in matched_categories:
                matched_categories.append(c)

        # 1. System-type routing
        type_cats = cls._detect_system_type(query_lower)
        if type_cats:
            for c in type_cats:
                add_cat(c)

        # 2. Keyword matching — merge explicit signals without overwriting system-type priority
        for category, keywords in cls.KEYWORD_CATEGORY_MAP.items():
            for kw in keywords:
                if kw in query_lower:
                    if category in ("healthcare_functional", "healthcare_admin"):
                        add_cat("Healthcare")
                    elif category in ("requirements", "sdlc"):
                        add_cat("Requirements")
                    else:
                        add_cat(category.capitalize())
                    break

        # Always add Healthcare for healthcare-domain queries
        if any(term in query_lower for term in [
            "patient", "hospital", "clinic", "doctor", "nurse", "medical",
            "healthcare", "health care", "clinical", "wearable", "monitoring"
        ]):
            add_cat("Healthcare")

        # 3. Default: Healthcare + Requirements — NOT Security
        if not matched_categories:
            add_cat("Healthcare")
            add_cat("Requirements")

        return matched_categories

    @classmethod
    def retrieve_evidence(
        cls,
        query: str,
        top_k: int = 6,
        target_categories: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Retrieves relevant chunks, deduplicates, sorts by similarity, and prepares evidence context.
        """
        categories = target_categories or cls.classify_query_categories(query)

        all_results: List[Dict[str, Any]] = []
        seen_ids = set()

        # 1. Primary vector query across categories
        raw_results = vector_store.query(query_text=query, n_results=top_k * 2)
        for r in raw_results:
            if r["id"] not in seen_ids:
                seen_ids.add(r["id"])
                all_results.append(r)

        # 2. Targeted category queries if specific categories were identified
        for cat in categories[:3]:
            cat_results = vector_store.query(query_text=query, n_results=3, category_filter=cat)
            for r in cat_results:
                if r["id"] not in seen_ids:
                    seen_ids.add(r["id"])
                    r["similarity_score"] = min(1.0, r["similarity_score"] + 0.05)
                    all_results.append(r)

        # 3. Sort by similarity score descending
        all_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        top_results = all_results[:top_k]

        citations = []
        evidence_blocks = []

        for idx, item in enumerate(top_results, 1):
            meta = item.get("metadata", {})
            title = meta.get("title", "Healthcare Knowledge Source")
            category = meta.get("category", "General")
            source = meta.get("source", "Standard Reference")
            jurisdiction = meta.get("jurisdiction", "General")
            relative_path = meta.get("relative_path", "")
            heading = meta.get("heading_hierarchy", "")

            content_snippet = item["content"].strip()
            snippet_summary = content_snippet[:260] + ("..." if len(content_snippet) > 260 else "")

            citations.append({
                "title": title,
                "category": category,
                "source": source,
                "jurisdiction": jurisdiction,
                "file_path": relative_path,
                "heading": heading,
                "snippet": snippet_summary,
                "similarity_score": item["similarity_score"]
            })

            evidence_blocks.append(
                f"[Evidence Source {idx}]: {title} (Category: {category}, Source: {source}, Jurisdiction: {jurisdiction})\n"
                f"Section: {heading}\n"
                f"{content_snippet}\n"
            )

        combined_evidence_text = "\n---\n".join(evidence_blocks) if evidence_blocks else "No relevant knowledge base passages found."
        is_sufficient = len(top_results) > 0 and (top_results[0]["similarity_score"] >= 0.40)

        return {
            "query": query,
            "detected_categories": categories,
            "citations": citations,
            "evidence_text": combined_evidence_text,
            "is_sufficient": is_sufficient,
            "top_similarity": top_results[0]["similarity_score"] if top_results else 0.0,
            "retrieved_count": len(top_results)
        }

    @classmethod
    def retrieve_for_requirement(
        cls,
        statement: str,
        req_category: str = "Functional",
        source_statement: str = "",
        top_k: int = 3
    ) -> Dict[str, Any]:
        """
        Retrieves specific, targeted RAG evidence for an individual atomic requirement,
        distinguishing directly supported vs RAG-grounded vs low-confidence items.
        """
        kb_cats = cls.REQ_CATEGORY_TO_KB_CATEGORIES.get(req_category, cls.classify_query_categories(statement))
        query_text = f"{statement} {source_statement}".strip()

        results: List[Dict[str, Any]] = []
        seen_ids = set()

        # 1. Category-targeted query first (prevents unrelated Security/Compliance docs from dominating Functional/NFR/IR)
        for cat in kb_cats[:2]:
            for r in vector_store.query(query_text=statement, n_results=max(2, top_k), category_filter=cat):
                if r["id"] not in seen_ids:
                    seen_ids.add(r["id"])
                    r["similarity_score"] = min(1.0, r["similarity_score"] + 0.08)
                    results.append(r)

        # 2. Global query for broader recall, down-ranking off-domain Security/Compliance for non-security reqs
        is_non_sec_req = req_category in ("Functional", "Non-Functional", "Interface & Interoperability")
        for r in vector_store.query(query_text=query_text, n_results=top_k * 2):
            if r["id"] not in seen_ids:
                seen_ids.add(r["id"])
                item_cat = str(r.get("metadata", {}).get("category", "")).strip()
                if is_non_sec_req and item_cat in ("Security", "Compliance"):
                    r["similarity_score"] = max(0.0, r["similarity_score"] - 0.08)
                results.append(r)

        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        top_results = results[:top_k]

        supporting_evidence = []
        for item in top_results:
            meta = item.get("metadata", {})
            content = item["content"].strip()
            excerpt = content[:240] + ("..." if len(content) > 240 else "")
            supporting_evidence.append({
                "title": meta.get("title", "Healthcare Knowledge Source"),
                "category": meta.get("category", "General"),
                "source": meta.get("source", "Standard Reference"),
                "jurisdiction": meta.get("jurisdiction", "General"),
                "file_path": meta.get("relative_path", ""),
                "heading": meta.get("heading_hierarchy", ""),
                "excerpt": excerpt,
                "snippet": excerpt,
                "similarity_score": item["similarity_score"],
            })

        top_sim = top_results[0]["similarity_score"] if top_results else 0.0
        has_source = bool(source_statement and source_statement.strip() and source_statement.lower() != "rag-grounded inference")

        if has_source and top_sim >= 0.40:
            support_type = "Direct + RAG-Grounded"
        elif has_source:
            support_type = "Direct (Use Case)"
        elif top_sim >= 0.48:
            support_type = "RAG-Grounded Inference"
        else:
            support_type = "Low-Confidence Inference"

        is_sufficient = has_source or top_sim >= 0.45

        return {
            "supporting_evidence": supporting_evidence,
            "top_similarity": top_sim,
            "support_type": support_type,
            "is_sufficient": is_sufficient,
        }


retriever = HealthcareRetriever()
