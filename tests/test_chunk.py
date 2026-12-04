from healthdesk import config
from healthdesk.chunk import chunk_topic, sections


def test_every_chunk_has_header_and_fits(topics):
    for t in topics:
        chunks = chunk_topic(t)
        assert chunks, t.title
        for c in chunks:
            assert c.text.startswith(f"Topic: {t.title}")
            assert c.n_words <= config.CHUNK_MAX_WORDS + 40  # + header


def test_no_text_is_lost(topics):
    for t in topics:
        joined = " ".join(c.text for c in chunk_topic(t))
        for _, body in sections(t.summary_text):
            for line in body.splitlines():
                assert line in joined, (t.title, line)


def test_sections_become_chunks(by_title):
    chunks = chunk_topic(by_title["Polycystic Ovary Syndrome"])
    assert len(chunks) >= 4
    assert any(c.section and "symptoms" in c.section.lower() for c in chunks)
    assert "also called: PCOS" in chunks[0].text
