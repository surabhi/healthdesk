"""Split topic summaries into retrieval chunks."""

import re

from . import config
from .schemas import Chunk, Topic


def header(t: Topic, section: str | None) -> str:
    """The first line(s) of every chunk, so each chunk says what it's about on its own."""
    names = t.also_called[:4]
    line = f"Topic: {t.title}" + (f" (also called: {', '.join(names)})" if names else "")
    return line + (f"\nSection: {section}" if section else "")


def sections(text: str) -> list[tuple[str | None, str]]:
    """Split on '## heading' lines -> [(heading or None, body)]; empty bodies are dropped."""
    out: list[tuple[str | None, str]] = []
    heading: str | None = None
    buf: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if "\n".join(buf).strip():
                out.append((heading, "\n".join(buf).strip()))
            heading, buf = line[3:].strip() or None, []
        else:
            buf.append(line)
    if "\n".join(buf).strip():
        out.append((heading, "\n".join(buf).strip()))
    return out


def _words(s: str) -> int:
    return len(s.split())


def _split_long(body: str) -> list[str]:
    """Split a long section on blank lines (then on lines), packing to CHUNK_MAX_WORDS with overlap."""
    blocks = [b for b in re.split(r"\n\s*\n", body) if b.strip()]
    pieces: list[str] = []
    for b in blocks:  # a single huge list becomes one block per line
        pieces.extend(b.splitlines() if _words(b) > config.CHUNK_MAX_WORDS else [b])
    out: list[str] = []
    cur: list[str] = []
    for p in pieces:
        if cur and _words("\n".join(cur + [p])) > config.CHUNK_MAX_WORDS:
            out.append("\n\n".join(cur))
            tail = cur[-1]
            cur = [tail] if _words(tail) <= config.CHUNK_OVERLAP_WORDS else []
        cur.append(p)
    if cur:
        out.append("\n\n".join(cur))
    return out


# WHAT: A topic's chunks: one per section, small neighbouring sections merged, long ones split with a
#       little overlap. Every chunk starts with header() (topic title, also-called names, section).
# WHY:  Section-sized chunks keep one idea per chunk (good citations); the header makes a chunk about
#       "Symptoms" findable by the topic name in both BM25 and embedding search.
# WHO CALLS: index.build.
def chunk_topic(t: Topic) -> list[Chunk]:
    merged: list[tuple[str | None, str]] = []
    for heading, body in sections(t.summary_text):
        if (
            merged
            and _words(merged[-1][1]) < config.CHUNK_MIN_WORDS
            and _words(merged[-1][1] + body) <= config.CHUNK_MAX_WORDS
        ):
            h0, b0 = merged[-1]
            body_with_heading = f"{heading}\n{body}" if heading else body
            merged[-1] = (h0 or heading, f"{b0}\n\n{body_with_heading}")
        else:
            merged.append((heading, body))
    chunks: list[Chunk] = []
    for heading, body in merged:
        for piece in _split_long(body) if _words(body) > config.CHUNK_MAX_WORDS else [body]:
            n = len(chunks)
            text = f"{header(t, heading)}\n\n{piece}"
            chunks.append(
                Chunk(chunk_id=f"{t.id}-{n}", topic_id=t.id, n=n, section=heading, text=text, n_words=_words(text))
            )
    return chunks
