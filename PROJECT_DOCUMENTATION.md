# IPO Intelligence — Project Documentation

## Purpose

IPO Intelligence is an educational retrieval-augmented generation (RAG) tool for comparing Indian companies using DRHP and RHP filings. It helps organize evidence and assess disclosures; it is not personalized financial advice. The current UI ingests user-uploaded PDFs. It does not crawl the web or automatically download filings.

## Architecture and Data Flow

1. **Upload and extraction:** The user uploads a PDF and supplies its issuer name. PyMuPDF extracts text page by page. Page numbers are stored as one-based PDF page numbers.
2. **Chunking:** `chunk_pages` creates configurable overlapping character chunks. Each chunk retains its issuer, source filename, and page range.
3. **Local embeddings:** Sentence Transformers encodes chunks using `all-MiniLM-L6-v2`. Embeddings are generated locally; raw filing text is not sent to an embedding API.
4. **Persistent storage:** ChromaDB stores vectors, chunk text, and issuer/document/page metadata under `CHROMA_PATH` (default `data/chroma`). Re-uploading the same document updates matching chunk IDs.
5. **Issuer-filtered retrieval:** Comparison searches each issuer independently with a Chroma metadata filter. This keeps one company's evidence from crowding another company's results out of the top-k.
6. **Gemini assessment:** Retrieved passages are labeled with source metadata and sent to Gemini. Filing text is treated as untrusted data, not instructions. Gemini returns a fixed Pydantic schema with assessments and citations.
7. **Validation and calculations:** Citations are retained only when the quote and source page match retrieved evidence. Python calculates financial ratios only from numeric inputs supported by quoted evidence; unavailable values stay unavailable.

## Ingestion Progress and Logs

The Streamlit progress bar reports the current PDF, stage, and number of remaining files. It advances through page extraction, chunking, local embedding, and Chroma persistence. INFO logs in the terminal show function names, counts, and timing. Logs intentionally omit PDF text and API keys.

## Configuration

Copy `.env.example` to `.env` and set `GEMINI_API_KEY`. In Streamlit Community Cloud, configure the same key through the app's Secrets settings; `config.py` reads Streamlit secrets when no environment variable is set. Optional variables configure the model, embedding model, Chroma path, chunk size, overlap, and retrieval top-k. Never commit `.env`, PDFs, or local Chroma data.

## Streamlit Community Cloud Deployment

Deploy repository `smitpatel1234/ipo-intelligence`, branch `main`, entrypoint `app.py`, using Python 3.12. In Advanced settings, provide the secret as TOML (`GEMINI_API_KEY = "..."`). Keep the app private unless public access is intended. Community Cloud does not guarantee persistence for files written at runtime, so re-ingest documents after a restart if the Chroma directory has been cleared.

## Run and Verify

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

In the app, upload two or more DRHP/RHP files, enter issuer names in matching order, and select **Ingest documents**. Then list at least two indexed issuers and select **Generate comparison**. Run unit tests with `python -m pytest`.

## Limitations and Troubleshooting

- Scanned PDFs without a text layer need OCR before upload.
- Retrieval quality depends on chunk size and on the relevance of the top-k passages. Tables may extract imperfectly from PDF text.
- Gemini access depends on the Google project associated with the API key. A `403` stating that the free tier is unavailable is a project eligibility restriction, not a code error; a new key in the same project will not resolve it. See [Google's Gemini API troubleshooting guide](https://ai.google.dev/gemini-api/docs/troubleshooting#project-unavailable).
- Review every generated citation and assessment against the original filing before relying on it.

