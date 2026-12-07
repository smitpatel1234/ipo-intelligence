# IPO Intelligence

An educational RAG MVP for comparing Indian IPO DRHP/RHP filings. It extracts page-level PDF text, chunks it, embeds locally with Sentence Transformers, stores vectors persistently in ChromaDB, retrieves evidence by issuer metadata, and asks Gemini for a structured, cited assessment. It does not provide personalized investment advice.

## Setup

Requires Python 3.11+ (Python 3.12 is a good default). In PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `.env`. The first embedding run downloads `all-MiniLM-L6-v2`. Gemini API usage may be subject to Google's current terms and quotas; no paid service is installed or purchased by this project.

## Deploy on Streamlit Community Cloud

The repository is ready to deploy from `main` with `app.py` as the entrypoint. In Community Cloud, create an app from `smitpatel1234/ipo-intelligence`, select Python 3.12 in Advanced settings, and add the following in the app's **Secrets** settings:

```toml
GEMINI_API_KEY = "your_key_here"
```

Never add the real key to GitHub. Set the app to private unless you intend to expose it publicly. Local Chroma files are not guaranteed to persist on Community Cloud, so uploaded filings may need to be re-ingested after an app restart. The Gemini project must be eligible for API use; an API key cannot bypass a project-level free-tier restriction.

## Run

```powershell
streamlit run app.py
```

Upload two or more DRHP/RHP PDFs, enter issuer names in the same order, and click **Ingest documents**. Then enter at least two indexed issuer names and generate a comparison. The local Chroma database is stored under `data/chroma/`.

During ingestion, the progress bar reports the active file, current stage, and number of files remaining. INFO-level logs show the function flow and item counts in the terminal where Streamlit was launched. Logs omit PDF text and API keys.

## Tests

```powershell
python -m pytest
```

Tests cover deterministic chunking and metadata, company filter wiring, and available financial ratios. LLM and embedding integration require network/model setup and are not called by unit tests.

## Notes

Page references are one-based PDF page numbers. Scanned PDFs need OCR before ingestion. The financial ratio module calculates ratios only when values are explicitly supplied; the LLM is instructed not to invent missing values. Update `AGENTS.md` when the project structure or command conventions change.

