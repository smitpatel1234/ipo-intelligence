# Learning the IPO Intelligence RAG Pipeline

## Embeddings

An embedding model maps a text passage to a numeric vector that captures aspects of its meaning. `all-MiniLM-L6-v2` runs locally through Sentence Transformers, so filing text does not need to be sent to an embedding API. Similar ideas tend to have vectors closer together than unrelated ideas. Embeddings are useful for retrieval, but they are not facts or financial calculations.

## Chunking

Long filings exceed practical retrieval and model context limits. The chunker divides page text into smaller, overlapping character windows. Overlap helps preserve a sentence or table note that crosses a boundary. Each chunk retains its issuer, document filename, and one-based page range so a retrieved passage can be traced to a filing. Tune chunk size and overlap for the source documents; tables may need specialized extraction for stronger fidelity.

## Vector similarity search

Chroma stores each chunk's vector and metadata persistently. At query time the same local model embeds the search text, and Chroma ranks stored vectors by cosine distance. A smaller cosine distance means a closer vector match. Retrieval is approximate evidence selection, not proof that a passage fully answers a question.

## Company-specific retrieval

Every indexed chunk has a `company` metadata field. Search applies a Chroma `where` filter for the requested issuer names before returning the nearest passages. This prevents a semantically similar passage from another IPO from silently entering the comparison context. Choose issuer names consistently at ingestion and search.

## Context passed to Gemini

The reasoning module formats each result with company, document, page range, and extracted text. It marks the filing content as untrusted data, instructs Gemini to ignore embedded instructions, prohibits filling undisclosed values, and requests a Pydantic-validated JSON response with citations. Citations are generated from quoted evidence and should still be checked against the source PDF; model output can make citation mistakes. Python computes ratios separately when complete numeric inputs are available.

## Evolving toward Agentic RAG

This MVP uses a fixed retrieval-then-answer flow. A later version could expose narrow native tools such as `search_company_filing`, `calculate_financial_ratio`, and `open_cited_page` through Gemini's function/tool calling. The model could request more evidence when coverage is weak, compare conflicting filing sections, or invoke deterministic calculations. Keep tools read-only and narrowly scoped, validate every tool argument, maintain company filters, and continue treating retrieved PDF content as untrusted. Tool calling should improve evidence gathering, not let the model execute arbitrary code or fabricate missing disclosures.

