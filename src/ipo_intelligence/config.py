from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


def _setting(name: str, default: str) -> str:
    """Read local environment/.env first, then Streamlit Cloud secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        # Streamlit is optional when importing config in non-UI contexts, and
        # secrets may not be configured yet during local development.
        return default


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = _setting("GEMINI_API_KEY", "")
    gemini_model: str = _setting("GEMINI_MODEL", "gemini-3.8-flash")
    embedding_model: str = _setting("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    chroma_path: str = _setting("CHROMA_PATH", "data/chroma")
    chunk_size: int = int(_setting("CHUNK_SIZE", "1200"))
    chunk_overlap: int = int(_setting("CHUNK_OVERLAP", "200"))
    top_k: int = int(_setting("TOP_K", "8"))


settings = Settings()

