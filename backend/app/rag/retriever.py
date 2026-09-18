import logging
import re
from typing import List, Dict, Any, Optional
from app.rag.vector_store import vector_store

logger = logging.getLogger(__name__)

class HealthcareRetriever:
    """
    RAG Retriever combining semantic search, keyword boosting, category routing,
    and grounded evidence assembly for local Qwen LLM.
    """

    KEYWORD_CATEGORY_MAP = {
        "security": ["security", "auth", "mfa", "rbac", "break-glass", "encryption", "audit", "session", "tls"],
        "privacy": ["privacy", "phi", "consent", "minimization", "retention", "de-identification", "42 cfr"],
        "compliance": ["hipaa", "compliance", "regulation", "fda", "samd", "hitech", "audit", "ocr", "penalty"],
        "interoperability": ["fhir", "hl7", "api", "dicom", "smart on fhir", "interoperability", "uscdi", "tefca"],
        "healthcare": ["ehr", "emr", "hospital", "patient", "clinical", "doctor", "nurse", "pharmacy", "lab", "appointment", "cpoe", "bcma"],
        "requirements": ["functional", "non-functional", "ambiguity", "conflict", "traceability", "acceptance criteria", "testable"],
        "sdlc": ["sdlc", "agile", "devsecops", "v-model", "waterfall", "spiral", "mcda", "verification", "validation"]
    }

    @classmethod
    def classify_query_categories(cls, query: str) -> List[str]:
        """Classify query into relevant knowledge categories."""
        query_lower = query.lower()
        matched_categories = set()

        for category, keywords in cls.KEYWORD_CATEGORY_MAP.items():
            for kw in keywords:
                if kw in query_lower:
                    matched_categories.add(category.capitalize())
                    break

        if not matched_categories:
            matched_categories.add("Healthcare")
            matched_categories.add("Security")

        return list(matched_categories)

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
        for cat in categories[:2]:
            cat_results = vector_store.query(query_text=query, n_results=3, category_filter=cat)
            for r in cat_results:
                if r["id"] not in seen_ids:
                    seen_ids.add(r["id"])
                    # Apply small category relevance boost
                    r["similarity_score"] = min(1.0, r["similarity_score"] + 0.05)
                    all_results.append(r)

        # 3. Sort by similarity score descending
        all_results.sort(key=lambda x: x["similarity_score"], reverse=True)
        top_results = all_results[:top_k]

        # 4. Assemble structured citations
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
            # Truncate for snippet display if long
            snippet_summary = content_snippet[:250] + ("..." if len(content_snippet) > 250 else "")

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

retriever = HealthcareRetriever()
