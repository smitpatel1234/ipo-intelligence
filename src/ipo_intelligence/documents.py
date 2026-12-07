from dataclasses import dataclass
from pathlib import Path
import hashlib
import logging

logger = logging.getLogger(__name__)


@dataclass
class PageText:
    page: int
    text: str


@dataclass
class TextChunk:
    chunk_id: str
    text: str
    company: str
    document: str
    page_start: int
    page_end: int


def extract_pdf(pdf_bytes: bytes) -> list[PageText]:
    """Extract text one page at a time; page numbering is one-based for citations."""
    logger.info("extract_pdf called: bytes=%d", len(pdf_bytes))
    import fitz
    pages: list[PageText] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        for index, page in enumerate(pdf):
            text = page.get_text("text").strip()
            if text:
                pages.append(PageText(page=index + 1, text=text))
    logger.info("extract_pdf complete: pages_with_text=%d", len(pages))
    return pages


def chunk_pages(pages: list[PageText], company: str, document: str,
                chunk_size: int = 1200, overlap: int = 200) -> list[TextChunk]:
    """Chunk page text while carrying source pages through every overlap."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0")
    logger.info("chunk_pages called: issuer=%s document=%s pages=%d chunk_size=%d overlap=%d",
                company, document, len(pages), chunk_size, overlap)
    output: list[TextChunk] = []
    # A single page-aware character stream makes chunk limits exact, including separators.
    nonempty = [p for p in pages if p.text.strip()]
    parts: list[str] = []
    page_spans: list[tuple[int, int, int]] = []
    offset = 0
    for page in nonempty:
        if parts:
            parts.append("\n")
            offset += 1
        start = offset
        parts.append(page.text)
        offset += len(page.text)
        page_spans.append((start, offset, page.page))
    full_text = "".join(parts)
    step = chunk_size - overlap
    for start in range(0, len(full_text), step):
        end = min(start + chunk_size, len(full_text))
        body = full_text[start:end].strip()
        if body:
            included = [page for page_start, page_end, page in page_spans
                        if page_start < end and page_end > start]
            digest = hashlib.sha1(f"{company}|{document}|{start}|{body}".encode()).hexdigest()[:16]
            output.append(TextChunk(digest, body, company, document, min(included), max(included)))
        if end == len(full_text):
            break
    logger.info("chunk_pages complete: issuer=%s document=%s chunks=%d", company, document, len(output))
    return output

