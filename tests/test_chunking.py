from ipo_intelligence.documents import PageText, chunk_pages


def test_chunking_respects_size_and_overlap_and_pages():
    pages = [PageText(1, "a" * 70), PageText(2, "b" * 45)]
    chunks = chunk_pages(pages, "Issuer", "offer.pdf", chunk_size=50, overlap=10)
    assert len(chunks) >= 3
    assert all(len(chunk.text) <= 50 for chunk in chunks)
    assert chunks[0].page_start == 1
    assert any(chunk.page_start == 2 for chunk in chunks)
    assert set(c.chunk_id for c in chunks) == set(c.chunk_id for c in chunk_pages(pages, "Issuer", "offer.pdf", 50, 10))


def test_chunking_rejects_invalid_configuration():
    try:
        chunk_pages([PageText(1, "data")], "A", "a.pdf", 10, 10)
    except ValueError:
        return
    assert False, "expected invalid chunk configuration to raise"

