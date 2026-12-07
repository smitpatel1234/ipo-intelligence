from dataclasses import dataclass
from pathlib import Path
import logging
from collections.abc import Callable
from .documents import TextChunk

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    text: str
    company: str
    document: str
    page_start: int
    page_end: int
    distance: float | None = None


class IPOStore:
    def __init__(self, path: str, model_name: str):
        logger.info("Opening Chroma persistent store: path=%s", path)
        import chromadb
        Path(path).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(
            "ipo_documents", metadata={"hnsw:space": "cosine"})
        self.model_name = model_name

    def add_chunks(self, chunks: list[TextChunk],
                   progress_callback: Callable[[str], None] | None = None) -> None:
        from .embeddings import embed_documents
        if not chunks:
            logger.warning("add_chunks skipped: no text chunks to store")
            return
        logger.info("add_chunks called: chunks=%d issuer=%s", len(chunks), chunks[0].company)
        vectors = embed_documents([c.text for c in chunks], self.model_name)
        if progress_callback:
            progress_callback("embedding_complete")
        # Stable chunk ids make repeated upload idempotent within the same company/document.
        logger.info("Writing vectors and metadata to ChromaDB: chunks=%d", len(chunks))
        self.collection.upsert(
            ids=[c.chunk_id for c in chunks], embeddings=vectors,
            documents=[c.text for c in chunks],
            metadatas=[{"company": c.company, "document": c.document,
                        "page_start": c.page_start, "page_end": c.page_end} for c in chunks])
        logger.info("ChromaDB upsert complete: chunks=%d", len(chunks))
        if progress_callback:
            progress_callback("storage_complete")

    def search(self, query: str, companies: list[str], top_k: int = 8) -> list[RetrievedChunk]:
        from .embeddings import embed_query
        if not companies:
            return []
        logger.info("search called: companies=%s top_k=%d", companies, top_k)
        query_vector = embed_query(query, self.model_name)
        result = self.collection.query(query_embeddings=[query_vector], n_results=top_k,
                                       where={"company": {"$in": companies}},
                                       include=["documents", "metadatas", "distances"])
        rows = []
        for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
            rows.append(RetrievedChunk(text, meta["company"], meta["document"],
                                       int(meta["page_start"]), int(meta["page_end"]), float(distance)))
        logger.info("search complete: companies=%s results=%d", companies, len(rows))
        return rows

