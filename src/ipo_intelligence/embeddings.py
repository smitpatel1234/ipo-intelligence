from functools import lru_cache
import logging
import time
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


@lru_cache(maxsize=2)
def load_model(model_name: str = "sentence-transformers/all-MiniLM-L6-v2") -> SentenceTransformer:
    logger.info("Loading local embedding model: %s", model_name)
    return SentenceTransformer(model_name)


def embed_documents(texts: list[str], model_name: str) -> list[list[float]]:
    if not texts:
        return []
    started = time.perf_counter()
    logger.info("embed_documents called: chunks=%d model=%s", len(texts), model_name)
    model = load_model(model_name)
    vectors = model.encode_document(texts, normalize_embeddings=True, show_progress_bar=False).tolist()
    logger.info("embed_documents complete: vectors=%d dimensions=%d elapsed_seconds=%.2f",
                len(vectors), len(vectors[0]) if vectors else 0, time.perf_counter() - started)
    return vectors


def embed_query(text: str, model_name: str) -> list[float]:
    logger.info("embed_query called: characters=%d model=%s", len(text), model_name)
    return load_model(model_name).encode_query(text, normalize_embeddings=True).tolist()

