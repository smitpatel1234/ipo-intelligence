from ipo_intelligence.reasoning import build_context
from ipo_intelligence.retrieval import RetrievedChunk


def test_context_keeps_citation_metadata():
    context = build_context([RetrievedChunk("Revenue increased 20%.", "Acme", "acme-rhp.pdf", 51, 52)])
    assert "Company: Acme" in context
    assert "Document: acme-rhp.pdf" in context
    assert "Pages: 51-52" in context
    assert "Revenue increased 20%." in context


def test_company_metadata_filter_is_applied():
    import sys
    from types import SimpleNamespace
    from ipo_intelligence.retrieval import IPOStore

    class FakeCollection:
        def query(self, **kwargs):
            self.kwargs = kwargs
            return {"documents": [["Revenue grew."]],
                    "metadatas": [[{"company": "Acme", "document": "a.pdf",
                                    "page_start": 4, "page_end": 4}]],
                    "distances": [[0.12]]}

    store = IPOStore.__new__(IPOStore)
    store.collection = FakeCollection()
    store.model_name = "test-model"
    previous = sys.modules.get("ipo_intelligence.embeddings")
    sys.modules["ipo_intelligence.embeddings"] = SimpleNamespace(
        embed_query=lambda query, model: [0.1, 0.2])
    try:
        results = store.search("revenue", ["Acme"], top_k=3)
    finally:
        if previous is None:
            del sys.modules["ipo_intelligence.embeddings"]
        else:
            sys.modules["ipo_intelligence.embeddings"] = previous

    assert store.collection.kwargs["where"] == {"company": {"$in": ["Acme"]}}
    assert store.collection.kwargs["n_results"] == 3
    assert results[0].company == "Acme"
    assert results[0].page_start == 4

