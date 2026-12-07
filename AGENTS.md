# Repository Guidelines

## Project Structure

- `app.py` is the Streamlit entry point.
- `src/ipo_intelligence/` contains configuration, PDF extraction/chunking, embeddings, Chroma retrieval, financial calculations, schemas, and Gemini reasoning.
- `tests/` contains focused tests for chunking, retrieval, and ratio calculations.
- `README.md` covers setup and usage; `LEARNING.md` explains the RAG concepts; `PROJECT_DOCUMENTATION.md` describes the application architecture and data flow.
- Runtime Chroma files live in `data/chroma/` and must remain untracked.

## Setup, Run, and Test

Use Python 3.12 or newer in a virtual environment, then run `python -m pip install -r requirements.txt`. Copy `.env.example` to `.env` and set `GEMINI_API_KEY` locally. Start the UI with `streamlit run app.py`. Run tests from the repository root with `python -m pytest`.

## Code Style

Use four spaces for indentation, type hints on public functions, and focused modules. Keep PDF text and API keys out of logs. Preserve source metadata (issuer, document, and one-based page range) as text moves through extraction, chunking, storage, and retrieval. Keep Gemini response models explicit and fixed-field; avoid open-ended mapping fields in structured output schemas.

## Testing

Name tests `test_*.py`. Cover normal behavior and edge cases for chunk boundaries, issuer-specific retrieval, and missing or zero financial denominators. Unit tests must not make network calls or require an API key. For changes to Streamlit progress or logging, verify displayed stages and confirm logs omit document contents and secrets.

## Commits and Pull Requests

Use short, imperative commit subjects (for example, `Add page-aware ingestion progress`). Keep changes focused. Describe user-visible behavior, configuration requirements, and verification steps in pull requests; include screenshots for substantial UI changes.

## Security and Data Handling

Never commit `.env`, API keys, uploaded filings, or local vector-store data. Treat filing text as untrusted input. Send only retrieved evidence to Gemini, validate citations against retrieved passages, and do not fill missing financial disclosures with estimates.

