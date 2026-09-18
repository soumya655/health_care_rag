import logging
from pathlib import Path
from typing import Dict, Any, Tuple
import yaml
from pypdf import PdfReader
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)

class DocumentLoader:
    """
    Parses PDF, DOCX, TXT, and Markdown files with graceful error handling.
    """

    @staticmethod
    def load_file(file_path: Path) -> Tuple[str, Dict[str, Any]]:
        """
        Reads document and returns (extracted_text, metadata).
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        suffix = file_path.suffix.lower()
        if suffix in [".md", ".markdown"]:
            return DocumentLoader._load_markdown(file_path)
        elif suffix in [".txt"]:
            return DocumentLoader._load_text(file_path)
        elif suffix in [".pdf"]:
            return DocumentLoader._load_pdf(file_path)
        elif suffix in [".docx", ".doc"]:
            return DocumentLoader._load_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}. Supported formats: PDF, DOCX, TXT, MD")

    @staticmethod
    def _load_markdown(file_path: Path) -> Tuple[str, Dict[str, Any]]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        metadata = {"file_type": "markdown", "filename": file_path.name}
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                try:
                    frontmatter = yaml.safe_load(parts[1])
                    if isinstance(frontmatter, dict):
                        metadata.update(frontmatter)
                    content = parts[2].strip()
                except Exception as e:
                    logger.warning(f"Error parsing YAML frontmatter in {file_path}: {e}")

        return content, metadata

    @staticmethod
    def _load_text(file_path: Path) -> Tuple[str, Dict[str, Any]]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return content, {"file_type": "text", "filename": file_path.name}

    @staticmethod
    def _load_pdf(file_path: Path) -> Tuple[str, Dict[str, Any]]:
        try:
            reader = PdfReader(str(file_path))
            pages_text = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                pages_text.append(text)
            full_text = "\n\n".join(pages_text)
            metadata = {
                "file_type": "pdf",
                "filename": file_path.name,
                "page_count": len(reader.pages)
            }
            return full_text, metadata
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            raise RuntimeError(f"Failed to parse PDF document: {str(e)}")

    @staticmethod
    def _load_docx(file_path: Path) -> Tuple[str, Dict[str, Any]]:
        try:
            doc = DocxDocument(str(file_path))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            full_text = "\n\n".join(paragraphs)
            metadata = {
                "file_type": "docx",
                "filename": file_path.name,
                "paragraph_count": len(paragraphs)
            }
            return full_text, metadata
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            raise RuntimeError(f"Failed to parse DOCX document: {str(e)}")
