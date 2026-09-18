import os
import json
import uuid
import logging
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.database.connection import get_db
from app.database.models import Document, DocumentChunk
from app.schemas import DocumentOut
from app.config import settings
from app.ingestion.document_loader import DocumentLoader
from app.ingestion.srs_parser import SRSSectionParser
from app.rag.vector_store import vector_store
from app.utils.audit_logger import record_audit_event

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    document_category: str = Form("Uploaded Requirements"),
    db: AsyncSession = Depends(get_db)
):
    """
    Uploads a document (PDF, DOCX, TXT, Markdown), analyzes structure for SRS sections,
    extracts raw text, saves to data/uploads/, and indexes into Chroma vector store.
    """
    suffix = Path(file.filename).suffix.lower()
    if suffix not in [".pdf", ".docx", ".doc", ".txt", ".md", ".markdown"]:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format '{suffix}'. Supported: PDF, DOCX, TXT, Markdown."
        )

    doc_id = f"DOC-{uuid.uuid4().hex[:8].upper()}"
    saved_path = settings.UPLOADS_DIR / f"{doc_id}_{file.filename}"

    # Save to disk
    content_bytes = await file.read()
    with open(saved_path, "wb") as f:
        f.write(content_bytes)

    # Parse and extract text
    try:
        raw_text, meta = DocumentLoader.load_file(saved_path)
    except Exception as e:
        if saved_path.exists():
            os.remove(saved_path)
        raise HTTPException(status_code=400, detail=f"Failed to extract document text: {str(e)}")

    # Analyze for SRS sections
    srs_analysis = SRSSectionParser.analyze_document_structure(raw_text)
    has_srs = srs_analysis.get("has_srs_section", False)

    meta["srs_detected"] = has_srs
    meta["srs_sections_count"] = srs_analysis.get("srs_sections_count", 0)
    meta["total_sections"] = srs_analysis.get("total_sections", 0)

    # Create DB record
    doc_record = Document(
        id=doc_id,
        filename=file.filename,
        file_type=suffix.replace(".", ""),
        file_path=str(saved_path),
        file_size=len(content_bytes),
        document_category="SRS Document" if has_srs else document_category,
        is_indexed=False,
        srs_section_detected=has_srs,
        metadata_json=json.dumps(meta),
        raw_content=raw_text
    )
    db.add(doc_record)
    await db.commit()

    # Index into vector store
    try:
        chunks_added = vector_store.index_single_document(
            doc_id=doc_id,
            file_path=saved_path,
            custom_metadata={
                "title": file.filename,
                "category": "SRS Document" if has_srs else document_category,
                "source": "Uploaded Document",
                "jurisdiction": "User Upload"
            }
        )
        doc_record.is_indexed = True
        await db.commit()
    except Exception as e:
        logger.error(f"Vector indexing failed for {doc_id}: {e}")

    await record_audit_event(
        db=db,
        event_type="DOCUMENT_UPLOADED",
        action=f"Uploaded {file.filename} (SRS Detected: {has_srs})",
        target_entity="Document",
        target_id=doc_id
    )

    return DocumentOut(
        id=doc_record.id,
        filename=doc_record.filename,
        file_type=doc_record.file_type,
        file_size=doc_record.file_size,
        document_category=doc_record.document_category,
        is_indexed=doc_record.is_indexed,
        srs_section_detected=doc_record.srs_section_detected,
        metadata_json=json.loads(doc_record.metadata_json or "{}"),
        created_at=doc_record.created_at
    )

@router.get("", response_model=List[DocumentOut])
async def list_documents(db: AsyncSession = Depends(get_db)):
    stmt = select(Document).order_by(Document.created_at.desc())
    res = await db.execute(stmt)
    docs = res.scalars().all()
    return [
        DocumentOut(
            id=d.id,
            filename=d.filename,
            file_type=d.file_type,
            file_size=d.file_size,
            document_category=d.document_category,
            is_indexed=d.is_indexed,
            srs_section_detected=d.srs_section_detected,
            metadata_json=json.loads(d.metadata_json or "{}"),
            created_at=d.created_at
        )
        for d in docs
    ]

@router.get("/{document_id}")
async def get_document(document_id: str, db: AsyncSession = Depends(get_db)):
    stmt = select(Document).where(Document.id == document_id)
    res = await db.execute(stmt)
    doc = res.scalars().first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    return {
        "id": doc.id,
        "filename": doc.filename,
        "file_type": doc.file_type,
        "file_size": doc.file_size,
        "document_category": doc.document_category,
        "is_indexed": doc.is_indexed,
        "srs_section_detected": doc.srs_section_detected,
        "metadata": json.loads(doc.metadata_json or "{}"),
        "raw_content": doc.raw_content,
        "created_at": doc.created_at
    }

@router.delete("/{document_id}")
async def delete_document(document_id: str, db: AsyncSession = Depends(get_db)):
    stmt = select(Document).where(Document.id == document_id)
    res = await db.execute(stmt)
    doc = res.scalars().first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Remove file on disk
    if os.path.exists(doc.file_path):
        try:
            os.remove(doc.file_path)
        except Exception as e:
            logger.warning(f"Could not remove file on disk: {e}")

    await db.delete(doc)
    await db.commit()

    await record_audit_event(
        db=db,
        event_type="DOCUMENT_DELETED",
        action=f"Deleted document {document_id}",
        target_entity="Document",
        target_id=document_id
    )

    return {"status": "success", "message": f"Document {document_id} deleted."}
