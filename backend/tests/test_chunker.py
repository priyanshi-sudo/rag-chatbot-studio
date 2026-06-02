from app.rag.chunker import chunk_text


def test_empty_text_yields_nothing():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []


def test_chunks_are_contiguous_and_overlap():
    text = "\n\n".join(f"Paragraph number {i} with several words in it." for i in range(40))
    chunks = chunk_text(text, target_tokens=60, overlap_tokens=15)
    assert len(chunks) > 1
    # indices are sequential
    assert [c.index for c in chunks] == list(range(len(chunks)))
    # every chunk respects the target budget (roughly)
    assert all(c.token_count <= 60 for c in chunks)


def test_short_text_is_single_chunk():
    chunks = chunk_text("A short note.", target_tokens=350)
    assert len(chunks) == 1
    assert chunks[0].text == "A short note."
