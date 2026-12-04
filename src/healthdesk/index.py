"""Build the SQLite + FTS5 index and the embedding matrix."""

import json
import shutil
import sqlite3
import uuid
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

import numpy as np

from . import config
from .chunk import chunk_topic
from .schemas import Topic

SCHEMA = """
CREATE TABLE topics (
  id TEXT PRIMARY KEY, title TEXT NOT NULL, url TEXT NOT NULL, date_created TEXT,
  meta_desc TEXT, also_called TEXT, see_refs TEXT, mesh TEXT, groups TEXT, related TEXT, links TEXT
);
CREATE TABLE chunks (
  rowid INTEGER PRIMARY KEY, chunk_id TEXT UNIQUE NOT NULL, topic_id TEXT NOT NULL REFERENCES topics(id),
  n INTEGER NOT NULL, section TEXT, text TEXT NOT NULL, n_words INTEGER NOT NULL
);
-- title and aliases are separate columns so BM25 can weight a topic-name match above a body match.
CREATE VIRTUAL TABLE chunks_fts USING fts5(title, aliases, body, tokenize='porter unicode61');
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
"""


def _fastembed_version() -> str:
    from importlib.metadata import version

    return version("fastembed")


def _embedder():
    from fastembed import TextEmbedding  # imported lazily: loading onnxruntime takes ~1 s

    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return TextEmbedding(config.EMBED_MODEL, cache_dir=str(config.MODELS_DIR))


def embed_passages(texts: list[str]) -> np.ndarray:
    vecs = np.array(list(_embedder().embed(texts, batch_size=64)), dtype=np.float32)
    return vecs / np.linalg.norm(vecs, axis=1, keepdims=True)


# WHAT: Builds a fresh index from topics into a temporary folder, checks it, then swaps it in place of
#       the old one. Embeddings are rows of embeddings.npz["vectors"] in chunk rowid order (row i =
#       rowid i+1); the npz also holds the build id written to the DB's meta table.
# WHY:  Always rebuilding from scratch keeps the index simple and reproducible (about a minute). The
#       swap means a failed or half-finished refresh never leaves a broken index behind; the sanity
#       gate (MIN_TOPICS) keeps the old index if the download looks wrong (docs/PLAN.md §7).
# WHO CALLS: main.cmd_refresh; the tests (with embed=False).
def build(
    topics: Iterable[Topic],
    source_date: str,
    data_dir: Path | None = None,
    embed: bool = True,
    min_topics: int = config.MIN_TOPICS,
    log=print,
) -> dict:
    data_dir = data_dir or config.DATA_DIR
    tmp = data_dir / "build.tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    db = sqlite3.connect(tmp / config.DB_PATH.name)
    db.executescript(SCHEMA)
    texts: list[str] = []
    n_topics = 0
    for t in topics:
        n_topics += 1
        db.execute(
            "INSERT INTO topics VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                t.id,
                t.title,
                t.url,
                t.date_created.isoformat() if t.date_created else None,
                t.meta_desc,
                json.dumps(t.also_called),
                json.dumps(t.see_refs),
                json.dumps(t.mesh),
                json.dumps(t.groups),
                json.dumps(t.related),
                json.dumps([link.model_dump() for link in t.links]),
            ),
        )
        aliases = " ; ".join(dict.fromkeys(t.also_called + t.see_refs))
        for c in chunk_topic(t):
            cur = db.execute(
                "INSERT INTO chunks (chunk_id, topic_id, n, section, text, n_words) VALUES (?,?,?,?,?,?)",
                (c.chunk_id, c.topic_id, c.n, c.section, c.text, c.n_words),
            )
            body = c.text.split("\n\n", 1)[1] if "\n\n" in c.text else c.text
            db.execute(
                "INSERT INTO chunks_fts (rowid, title, aliases, body) VALUES (?,?,?,?)",
                (cur.lastrowid, t.title, aliases, (c.section or "") + "\n" + body),
            )
            texts.append(c.text)
    if n_topics < min_topics:
        db.close()
        shutil.rmtree(tmp)
        raise RuntimeError(f"Only {n_topics} topics in the download (expected {min_topics}+); kept the old index.")
    build_id = uuid.uuid4().hex[:12]
    meta = {
        "build_id": build_id,  # also saved inside embeddings.npz, so a mismatched pair is caught (I9)
        "source_date": source_date,
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "topics": str(n_topics),
        "chunks": str(len(texts)),
        "embed_model": config.EMBED_MODEL if embed else "",
        "fastembed_version": _fastembed_version() if embed else "",
    }
    db.executemany("INSERT INTO meta VALUES (?,?)", meta.items())
    db.commit()
    db.close()
    if embed:
        log(f"Embedding {len(texts)} chunks with {config.EMBED_MODEL} (first run downloads the model, ~70 MB)...")
        np.savez(tmp / config.EMB_PATH.name, vectors=embed_passages(texts), build_id=np.array(build_id))
    for old in ("embeddings.npy",):  # the pre-I9 format
        (data_dir / old).unlink(missing_ok=True)
    # Embeddings first, then the DB. The two replaces aren't one atomic step, but a crash between them
    # leaves files with different build ids, which the Retriever refuses to load (review I9).
    for name in (config.EMB_PATH.name, config.DB_PATH.name):
        if (tmp / name).exists():
            (tmp / name).replace(data_dir / name)
        elif (data_dir / name).exists():
            (data_dir / name).unlink()  # don't keep embeddings that no longer match the chunks
    shutil.rmtree(tmp)
    return meta


def read_meta(db_path: Path | None = None) -> dict:
    db = sqlite3.connect(db_path or config.DB_PATH)
    try:
        return dict(db.execute("SELECT key, value FROM meta"))
    finally:
        db.close()
