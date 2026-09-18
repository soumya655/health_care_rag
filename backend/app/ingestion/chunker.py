import re
from typing import List, Dict, Any

class DocumentChunker:
    """
    Splits documents into coherent chunks while preserving YAML frontmatter metadata
    and section heading hierarchies.
    """

    @classmethod
    def chunk_document(
        cls,
        text: str,
        doc_metadata: Dict[str, Any],
        target_chunk_size: int = 800,
        chunk_overlap: int = 150
    ) -> List[Dict[str, Any]]:
        """
        Produces structural chunks with parent context.
        """
        # Split by markdown headings or paragraphs
        sections = re.split(r"\n(?=#{1,4}\s+)", text)
        chunks: List[Dict[str, Any]] = []
        chunk_index = 0

        current_hierarchy: List[str] = []

        for section in sections:
            section_clean = section.strip()
            if not section_clean:
                continue

            # Check if this section starts with a heading
            header_match = re.match(r"^(#{1,4})\s+(.+)$", section_clean, re.MULTILINE)
            if header_match:
                level = len(header_match.group(1))
                heading_text = header_match.group(2).strip()
                # Maintain hierarchy stack
                if level <= len(current_hierarchy):
                    current_hierarchy = current_hierarchy[:level - 1]
                current_hierarchy.append(heading_text)

            hierarchy_str = " > ".join(current_hierarchy) if current_hierarchy else "General"

            # If section fits within target chunk size, keep intact
            if len(section_clean) <= target_chunk_size + 200:
                chunks.append(cls._create_chunk_dict(
                    content=section_clean,
                    chunk_index=chunk_index,
                    doc_metadata=doc_metadata,
                    hierarchy=hierarchy_str
                ))
                chunk_index += 1
            else:
                # Subdivide by paragraphs
                paragraphs = section_clean.split("\n\n")
                current_subchunk = []
                current_length = 0

                for para in paragraphs:
                    para_clean = para.strip()
                    if not para_clean:
                        continue
                    if current_length + len(para_clean) > target_chunk_size and current_subchunk:
                        chunk_text = "\n\n".join(current_subchunk)
                        chunks.append(cls._create_chunk_dict(
                            content=chunk_text,
                            chunk_index=chunk_index,
                            doc_metadata=doc_metadata,
                            hierarchy=hierarchy_str
                        ))
                        chunk_index += 1
                        current_subchunk = [para_clean]
                        current_length = len(para_clean)
                    else:
                        current_subchunk.append(para_clean)
                        current_length += len(para_clean)

                if current_subchunk:
                    chunk_text = "\n\n".join(current_subchunk)
                    chunks.append(cls._create_chunk_dict(
                        content=chunk_text,
                        chunk_index=chunk_index,
                        doc_metadata=doc_metadata,
                        hierarchy=hierarchy_str
                    ))
                    chunk_index += 1

        return chunks

    @staticmethod
    def _create_chunk_dict(
        content: str,
        chunk_index: int,
        doc_metadata: Dict[str, Any],
        hierarchy: str
    ) -> Dict[str, Any]:
        meta = dict(doc_metadata)
        meta["chunk_index"] = chunk_index
        meta["heading_hierarchy"] = hierarchy
        return {
            "chunk_index": chunk_index,
            "content": content,
            "heading_hierarchy": hierarchy,
            "metadata": meta
        }
