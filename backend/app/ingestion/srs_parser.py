import re
from typing import List, Dict, Any, Optional

class SRSSectionParser:
    """
    Context-aware parser that identifies and isolates Software Requirements
    Specification (SRS) sections within large multi-purpose documents.
    Detects section hierarchy, requirement density, and preserves parent structure.
    """

    SRS_HEADING_PATTERNS = [
        r"^(?:(?:section\s+)?(?:\d+\.?)+\s+)?software\s+requirements?\s+specification",
        r"^(?:(?:section\s+)?(?:\d+\.?)+\s+)?(?:system|functional)\s+requirements(?:\s+specification)?",
        r"^(?:(?:section\s+)?(?:\d+\.?)+\s+)?specific\s+requirements",
        r"^(?:(?:section\s+)?(?:\d+\.?)+\s+)?requirements\s+analysis\s+and\s+specifications",
    ]

    REQUIREMENT_IDENTIFIER_PATTERN = re.compile(
        r"\b(?:REQ|FR|NFR|SEC|PRIV|SAF|BR|UC|US)[-_][A-Z0-9]+[-_][0-9]+\b|\bREQ[-_][0-9]+\b",
        re.IGNORECASE
    )

    NORMATIVE_KEYWORDS = re.compile(r"\b(SHALL|SHALL NOT|MUST|MUST NOT|SHOULD|REQUIRED)\b")

    @classmethod
    def analyze_document_structure(cls, text: str) -> Dict[str, Any]:
        """
        Scans document text, calculates requirement density per section,
        and identifies bounded SRS blocks.
        """
        lines = text.split("\n")
        sections: List[Dict[str, Any]] = []
        current_section = {
            "title": "Document Header",
            "level": 1,
            "start_line": 0,
            "lines": [],
            "req_count": 0,
            "normative_count": 0
        }

        for idx, line in enumerate(lines):
            header_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            numbered_match = re.match(r"^(\d+(?:\.\d+)*)\s+([A-Z][A-Za-z0-9\s,\-\(\)]+)$", line.strip())

            is_new_section = False
            title = ""
            level = 1

            if header_match:
                is_new_section = True
                level = len(header_match.group(1))
                title = header_match.group(2).strip()
            elif numbered_match and len(line.strip()) < 80:
                is_new_section = True
                level = numbered_match.group(1).count(".") + 1
                title = line.strip()

            if is_new_section:
                if current_section["lines"]:
                    current_section["end_line"] = idx - 1
                    current_section["text"] = "\n".join(current_section["lines"])
                    sections.append(current_section)
                current_section = {
                    "title": title,
                    "level": level,
                    "start_line": idx,
                    "lines": [line],
                    "req_count": 0,
                    "normative_count": 0
                }
            else:
                current_section["lines"].append(line)
                req_matches = cls.REQUIREMENT_IDENTIFIER_PATTERN.findall(line)
                norm_matches = cls.NORMATIVE_KEYWORDS.findall(line)
                current_section["req_count"] += len(req_matches)
                current_section["normative_count"] += len(norm_matches)

        if current_section["lines"]:
            current_section["end_line"] = len(lines) - 1
            current_section["text"] = "\n".join(current_section["lines"])
            sections.append(current_section)

        # Classify sections: calculate requirement density
        srs_sections = []
        total_req_identifiers = sum(s["req_count"] for s in sections)

        for sec in sections:
            word_count = len(sec["text"].split())
            density = (sec["req_count"] * 10 + sec["normative_count"]) / max(1, word_count) * 100

            # Match title keywords
            title_is_srs = any(
                re.search(p, sec["title"], re.IGNORECASE) for p in cls.SRS_HEADING_PATTERNS
            )

            is_srs = title_is_srs or (sec["req_count"] >= 3) or (density > 3.0 and sec["normative_count"] >= 2)
            sec["is_srs_section"] = is_srs
            sec["density_score"] = round(density, 2)
            if is_srs:
                srs_sections.append(sec)

        return {
            "has_srs_section": len(srs_sections) > 0,
            "srs_sections_count": len(srs_sections),
            "total_sections": len(sections),
            "total_requirement_tokens": total_req_identifiers,
            "srs_sections": [
                {
                    "title": s["title"],
                    "start_line": s["start_line"],
                    "end_line": s["end_line"],
                    "req_count": s["req_count"],
                    "normative_count": s["normative_count"],
                    "density_score": s["density_score"]
                }
                for s in srs_sections
            ],
            "extracted_srs_blocks": [s["text"] for s in srs_sections]
        }
