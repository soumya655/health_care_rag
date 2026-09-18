import os
from pathlib import Path
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException
import yaml
from app.config import settings
from app.rag.vector_store import vector_store

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base"])

@router.get("")
async def get_knowledge_base_overview():
    """
    Returns curated knowledge base overview: total categories, total files,
    file list with YAML frontmatter metadata, and vector index status.
    """
    kb_dir = settings.KB_DIR
    categories_dict: Dict[str, List[Dict[str, Any]]] = {}
    total_files = 0

    for cat_dir in sorted(kb_dir.iterdir()):
        if not cat_dir.is_dir():
            continue
        cat_name = cat_dir.name
        categories_dict[cat_name] = []

        for fpath in sorted(cat_dir.glob("*.md")):
            total_files += 1
            meta = {
                "filename": fpath.name,
                "title": fpath.stem.replace("_", " ").title(),
                "relative_path": f"{cat_name}/{fpath.name}",
                "size_bytes": fpath.stat().st_size
            }
            # Read frontmatter
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read(1500)
                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 3:
                        front = yaml.safe_load(parts[1])
                        if isinstance(front, dict):
                            meta.update(front)
            except Exception:
                pass

            categories_dict[cat_name].append(meta)

    vector_count = vector_store.collection.count()

    return {
        "status": "ready",
        "kb_version": settings.KB_VERSION,
        "total_categories": len(categories_dict),
        "total_files": total_files,
        "indexed_chunks": vector_count,
        "categories": categories_dict
    }

@router.get("/file/{category}/{filename}")
async def get_knowledge_document(category: str, filename: str):
    """
    Retrieves the complete content of a curated knowledge base document.
    """
    target_path = settings.KB_DIR / category / filename
    if not target_path.exists() or not target_path.is_file():
        raise HTTPException(status_code=404, detail="Knowledge base document not found.")

    with open(target_path, "r", encoding="utf-8") as f:
        content = f.read()

    meta = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                meta = yaml.safe_load(parts[1]) or {}
                body = parts[2].strip()
            except Exception:
                pass

    return {
        "filename": filename,
        "category": category,
        "metadata": meta,
        "content": body,
        "raw_markdown": content
    }

@router.post("/rebuild")
async def rebuild_knowledge_base():
    """
    Forces a complete re-index of all 58 curated knowledge base documents in ChromaDB.
    """
    result = vector_store.index_all_knowledge_base(force_rebuild=True)
    return {
        "status": "rebuilt",
        "result": result
    }
