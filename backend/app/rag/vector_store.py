import os
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from app.config import settings
from app.ingestion.document_loader import DocumentLoader
from app.ingestion.chunker import DocumentChunker

logger = logging.getLogger(__name__)

class HealthcareVectorStore:
    """
    Manages vector storage and semantic retrieval for the curated healthcare knowledge base
    and uploaded documents using ChromaDB.
    """
    _instance: Optional["HealthcareVectorStore"] = None

    def __init__(self):
        self.persist_path = str(settings.VECTORSTORE_DIR)
        self.client = chromadb.PersistentClient(path=self.persist_path)
        self.collection_name = "healthcare_kb"
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Healthcare RAG Curated Domain Knowledge Base"}
        )

    @classmethod
    def get_instance(cls) -> "HealthcareVectorStore":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def index_all_knowledge_base(self, force_rebuild: bool = False) -> Dict[str, Any]:
        """
        Indexes all 58 curated documents in data/knowledge_base/.
        Preserves YAML metadata and heading hierarchy.
        """
        existing_count = self.collection.count()
        if existing_count > 0 and not force_rebuild:
            logger.info(f"Knowledge base already indexed with {existing_count} chunks.")
            return {"status": "already_indexed", "chunks_count": existing_count}

        if force_rebuild:
            logger.info("Rebuilding vector store collection...")
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Healthcare RAG Curated Domain Knowledge Base"}
            )

        kb_dir = settings.KB_DIR
        total_chunks = 0
        indexed_files = 0

        documents_to_add = []
        metadatas_to_add = []
        ids_to_add = []

        for category_dir in kb_dir.iterdir():
            if not category_dir.is_dir():
                continue
            for file_path in category_dir.glob("*.md"):
                try:
                    content, meta = DocumentLoader.load_file(file_path)
                    meta["relative_path"] = str(file_path.relative_to(kb_dir))
                    meta["doc_source"] = "CuratedKnowledgeBase"

                    # Ensure standard fields
                    meta["category"] = meta.get("category", category_dir.name.capitalize())
                    meta["title"] = meta.get("title", file_path.stem.replace("_", " ").title())
                    meta["source"] = meta.get("source", "Standard Healthcare Framework")
                    meta["jurisdiction"] = meta.get("jurisdiction", "General Healthcare")
                    meta["version"] = str(meta.get("version", "1.0"))

                    chunks = DocumentChunker.chunk_document(content, meta)
                    for chunk in chunks:
                        chunk_id = f"KB_{file_path.stem}_{chunk['chunk_index']}"
                        # Chroma requires metadata values to be str, int, float or bool
                        clean_meta = {}
                        for k, v in chunk["metadata"].items():
                            if isinstance(v, (str, int, float, bool)):
                                clean_meta[k] = v
                            else:
                                clean_meta[k] = str(v)

                        documents_to_add.append(chunk["content"])
                        metadatas_to_add.append(clean_meta)
                        ids_to_add.append(chunk_id)
                        total_chunks += 1

                    indexed_files += 1
                except Exception as e:
                    logger.error(f"Failed to index {file_path}: {e}")

        # Batch add to Chroma
        if documents_to_add:
            batch_size = 100
            for i in range(0, len(documents_to_add), batch_size):
                self.collection.add(
                    documents=documents_to_add[i:i + batch_size],
                    metadatas=metadatas_to_add[i:i + batch_size],
                    ids=ids_to_add[i:i + batch_size]
                )

        logger.info(f"Successfully indexed {indexed_files} files into {total_chunks} vector chunks.")
        return {
            "status": "success",
            "indexed_files": indexed_files,
            "total_chunks": total_chunks
        }

    def index_single_document(
        self,
        doc_id: str,
        file_path: Path,
        custom_metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Indexes an uploaded user document into the vector store.
        """
        content, meta = DocumentLoader.load_file(file_path)
        if custom_metadata:
            meta.update(custom_metadata)
        meta["doc_source"] = "UserUpload"
        meta["document_id"] = doc_id

        chunks = DocumentChunker.chunk_document(content, meta)
        documents = []
        metadatas = []
        ids = []

        for chunk in chunks:
            chunk_id = f"DOC_{doc_id}_{chunk['chunk_index']}"
            clean_meta = {}
            for k, v in chunk["metadata"].items():
                if isinstance(v, (str, int, float, bool)):
                    clean_meta[k] = v
                else:
                    clean_meta[k] = str(v)

            documents.append(chunk["content"])
            metadatas.append(clean_meta)
            ids.append(chunk_id)

        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

        return len(documents)

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        category_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Queries Chroma vector store with optional category filtering.
        """
        where_clause = None
        if category_filter:
            where_clause = {"category": category_filter}

        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=min(n_results, max(1, self.collection.count())),
                where=where_clause
            )
        except Exception as e:
            logger.error(f"ChromaDB query error: {e}")
            return []

        formatted_results = []
        if results and results.get("documents") and results["documents"][0]:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
            distances = results["distances"][0] if results.get("distances") else [0.5] * len(docs)
            ids = results["ids"][0] if results.get("ids") else [""] * len(docs)

            for doc, meta, dist, cid in zip(docs, metas, distances, ids):
                # Cosine/L2 distance conversion to similarity score (0.0 to 1.0)
                sim_score = max(0.0, min(1.0, 1.0 - (dist / 2.0)))
                formatted_results.append({
                    "id": cid,
                    "content": doc,
                    "metadata": meta,
                    "similarity_score": round(sim_score, 3)
                })

        return formatted_results

vector_store = HealthcareVectorStore.get_instance()
