from pathlib import Path
import sys
import logging

# Streamlit runs this file from the repository root; expose the src-layout package.
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import streamlit as st
from ipo_intelligence.config import settings
from ipo_intelligence.documents import extract_pdf, chunk_pages
from ipo_intelligence.retrieval import IPOStore
from ipo_intelligence.reasoning import compare_ipos

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s.%(funcName)s: %(message)s",
)
logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger("ipo_intelligence.app")

st.set_page_config(page_title="IPO Intelligence", page_icon="📊", layout="wide")
st.title("IPO Intelligence")
st.caption("Evidence-based comparison of Indian IPO offer documents. This is research support, not investment advice.")

with st.sidebar:
    st.header("Document library")
    if not settings.gemini_api_key:
        st.warning("Set GEMINI_API_KEY in `.env` locally or in Streamlit Cloud app secrets before comparing.")
    uploads = st.file_uploader("Upload DRHP / RHP PDFs", type="pdf", accept_multiple_files=True)
    company_names = st.text_input("Issuer names, in upload order (comma separated)",
                                  placeholder="Example: Acme Industries, Sample Technologies")
    chunk_size = st.number_input("Chunk size (characters)", min_value=300, max_value=5000,
                                 value=settings.chunk_size, step=100)
    overlap = st.number_input("Chunk overlap", min_value=0, max_value=int(chunk_size)-1,
                              value=min(settings.chunk_overlap, int(chunk_size)-1), step=50)
    if st.button("Ingest documents", type="primary", disabled=not uploads):
        names = [n.strip() for n in company_names.split(",") if n.strip()]
        if len(names) != len(uploads):
            st.error("Enter exactly one issuer name per uploaded PDF, in the same order.")
        else:
            total_files = len(uploads)
            total_chunks = 0
            progress = st.progress(0, text="Preparing document ingestion…")
            status = st.status("Ingestion progress", expanded=True)
            st.caption("Flow: PDF bytes → page text → overlapping chunks → local embeddings → ChromaDB.")
            logger.info("Ingestion started: files=%d chunk_size=%d overlap=%d", total_files,
                        int(chunk_size), int(overlap))

            try:
                store = IPOStore(settings.chroma_path, settings.embedding_model)
                for index, (upload, company) in enumerate(zip(uploads, names)):
                    pending = total_files - index - 1
                    file_fraction = 1 / total_files

                    def report_stage(stage: str, fraction: float) -> None:
                        overall = min(1.0, (index + fraction) * file_fraction)
                        label = (f"PDF {index + 1}/{total_files}: {upload.name} — {stage} "
                                 f"({pending} remaining after this PDF)")
                        progress.progress(overall, text=label)
                        status.write(label)

                    report_stage("extracting pages", 0.05)
                    pdf_bytes = upload.getvalue()
                    logger.info("Ingesting file=%s issuer=%s bytes=%d", upload.name, company, len(pdf_bytes))
                    pages = extract_pdf(pdf_bytes)
                    report_stage(f"extracted {len(pages)} text pages; chunking", 0.25)

                    chunks = chunk_pages(pages, company, upload.name, int(chunk_size), int(overlap))
                    total_chunks += len(chunks)
                    report_stage(f"created {len(chunks)} chunks; embedding and storing", 0.40)

                    def storage_progress(stage: str) -> None:
                        fraction = 0.78 if stage == "embedding_complete" else 0.96
                        label = "local embeddings complete" if stage == "embedding_complete" else "stored in ChromaDB"
                        logger.info("File stage complete: file=%s stage=%s", upload.name, stage)
                        report_stage(label, fraction)

                    store.add_chunks(chunks, progress_callback=storage_progress)
                    report_stage("finished", 1.0)
                    logger.info("File ingestion complete: file=%s chunks=%d", upload.name, len(chunks))

                progress.progress(1.0, text=f"Ingestion complete: {total_files} PDF(s), {total_chunks} chunks")
                status.update(label="Ingestion complete", state="complete", expanded=False)
                st.success(f"Indexed {total_chunks} chunks from {total_files} PDF(s).")
                logger.info("Ingestion complete: files=%d chunks=%d", total_files, total_chunks)
            except Exception as exc:
                status.update(label="Ingestion failed", state="error", expanded=True)
                logger.exception("Document ingestion failed")
                st.error(f"Ingestion failed: {exc}")

st.subheader("Compare issuers")
company_list = st.text_input("Issuer names to compare (comma separated)",
                             placeholder="Example: Acme Industries, Sample Technologies")
top_k = st.slider("Evidence passages per comparison", min_value=2, max_value=20, value=settings.top_k)
if st.button("Generate comparison", type="primary"):
    companies = [c.strip() for c in company_list.split(",") if c.strip()]
    if len(companies) < 2:
        st.error("Enter at least two issuer names.")
    else:
        try:
            store = IPOStore(settings.chroma_path, settings.embedding_model)
            query = ("Compare revenue growth profitability debt financial health cash flow valuation "
                     "business potential risk factors and utilization of IPO proceeds for " + ", ".join(companies))
            # Retrieve per issuer so a global top-k cannot crowd one company out.
            logger.info("Comparison started: companies=%s top_k_per_company=%d", companies, top_k)
            evidence = [chunk for company in companies
                        for chunk in store.search(query, [company], top_k)]
            logger.info("Retrieval complete: passages=%d", len(evidence))
            report = compare_ipos(settings.gemini_api_key, settings.gemini_model, companies, evidence)
            logger.info("Gemini assessment complete: companies=%d", len(report.companies))
            for company in report.companies:
                st.header(company.company)
                rows = []
                for label, key in [("Revenue growth", "revenue_growth"), ("Profitability", "profitability"),
                                   ("Debt & financial health", "debt_financial_health"), ("Cash flow", "cash_flow"),
                                   ("Valuation", "valuation"), ("Business potential", "business_potential"),
                                   ("Risk factors", "risk_factors"), ("IPO proceeds", "ipo_proceeds")]:
                    metric = getattr(company, key)
                    citations = "; ".join(f"{c.document}, p. {c.page}: ‘{c.quote}’" for c in metric.citations)
                    rows.append({"Dimension": label, "Disclosed / assessment": metric.value,
                                 "Analysis": metric.assessment, "Evidence": citations or "No retrieved citation"})
                st.dataframe(rows, use_container_width=True, hide_index=True)
                ratios = company.ratios.model_dump(exclude_none=True)
                if ratios:
                    st.write("Calculated ratios (only where source values were sufficient):", ratios)
            st.subheader("Comparative risk analysis")
            st.write(report.comparative_risk_analysis)
            st.subheader("Investment assessment")
            st.write(report.investment_assessment)
            if report.limitations:
                st.subheader("Evidence limitations")
                for limitation in report.limitations:
                    st.write(f"- {limitation}")
            with st.expander("Retrieved source passages"):
                for chunk in evidence:
                    st.markdown(f"**{chunk.company} — {chunk.document}, pages {chunk.page_start}–{chunk.page_end}**")
                    st.write(chunk.text)
        except Exception as exc:
            logger.exception("Comparison failed")
            st.error(str(exc))

st.info("Use complete DRHP/RHP filings where possible. Scanned PDFs without a text layer require OCR before ingestion.")

