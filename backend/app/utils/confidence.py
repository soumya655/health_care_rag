from typing import List, Dict, Any

def calculate_confidence(
    retrieved_citations: List[Dict[str, Any]],
    query_length: int,
    extracted_items_count: int,
    validation_issues_count: int = 0,
    has_conflict: bool = False
) -> Dict[str, Any]:
    """
    Deterministically calculates evidence and confidence metrics without asking the LLM.
    Uses retrieval similarity scores, evidence coverage, validation penalties, and conflicts.
    """
    if not retrieved_citations:
        return {
            "overall_confidence": 0.35,
            "evidence_coverage": 0.10,
            "retrieval_relevance": 0.0,
            "contradiction_score": 0.0,
            "is_sufficient_evidence": False,
            "confidence_level": "Insufficient"
        }

    # 1. Retrieval relevance: average of top similarities (normalized 0 to 1)
    similarities = [c.get("similarity_score", 0.5) for c in retrieved_citations]
    avg_relevance = sum(similarities) / len(similarities)
    max_relevance = max(similarities) if similarities else 0.0

    # 2. Evidence coverage: based on number of distinct relevant sources and categories
    sources = set(c.get("source", "") for c in retrieved_citations)
    categories = set(c.get("category", "") for c in retrieved_citations)
    coverage = min(1.0, (len(sources) * 0.25) + (len(categories) * 0.25) + (len(retrieved_citations) * 0.1))

    # 3. Penalties for validation issues and conflicts
    penalty = (validation_issues_count * 0.08)
    if has_conflict:
        penalty += 0.20
    penalty = min(0.45, penalty)

    # 4. Overall confidence formula
    raw_confidence = (max_relevance * 0.40) + (avg_relevance * 0.30) + (coverage * 0.30) - penalty
    overall_confidence = max(0.20, min(0.98, round(raw_confidence, 2)))

    # Determine confidence classification
    is_sufficient = overall_confidence >= 0.65 and len(retrieved_citations) >= 1
    if overall_confidence >= 0.85:
        confidence_level = "High"
    elif overall_confidence >= 0.65:
        confidence_level = "Moderate"
    elif overall_confidence >= 0.45:
        confidence_level = "Low"
    else:
        confidence_level = "Insufficient"

    return {
        "overall_confidence": overall_confidence,
        "evidence_coverage": round(coverage, 2),
        "retrieval_relevance": round(avg_relevance, 2),
        "contradiction_score": 0.40 if has_conflict else 0.0,
        "is_sufficient_evidence": is_sufficient,
        "confidence_level": confidence_level
    }
