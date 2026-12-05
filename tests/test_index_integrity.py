"""The Retriever refuses embeddings that don't belong to its index (docs/reviews/adversarial-review.md I9).

Uses a fake embedding file, so no model download is needed."""

import sqlite3

import numpy as np
import pytest

from healthdesk import config
from healthdesk.index import build, read_meta
from healthdesk.parse import iter_topics
from healthdesk.retrieve import Retriever

from .conftest import FIXTURE


@pytest.fixture
def index(tmp_path):
    meta = build(iter_topics(FIXTURE), "2026-12-04", data_dir=tmp_path, embed=False, min_topics=0, log=lambda *_: None)
    db = sqlite3.connect(tmp_path / "healthdesk.sqlite")
    db.execute("UPDATE meta SET value = ? WHERE key = 'embed_model'", (config.EMBED_MODEL,))
    db.commit()
    db.close()
    return tmp_path, meta


def write_npz(path, n, build_id):
    np.savez(path / "embeddings.npz", vectors=np.ones((n, 4), dtype=np.float32), build_id=np.array(build_id))


def retriever(path):
    return Retriever(db_path=path / "healthdesk.sqlite", emb_path=path / "embeddings.npz")


def test_matching_embeddings_load(index):
    path, meta = index
    write_npz(path, int(meta["chunks"]), meta["build_id"])
    assert retriever(path).embeddings.shape == (int(meta["chunks"]), 4)


def test_embeddings_from_another_build_are_refused(index):
    path, meta = index
    write_npz(path, int(meta["chunks"]), "someotherbuild")
    with pytest.raises(FileNotFoundError, match="different build"):
        _ = retriever(path).embeddings


def test_wrong_row_count_is_refused(index):
    path, meta = index
    write_npz(path, int(meta["chunks"]) - 1, meta["build_id"])
    with pytest.raises(FileNotFoundError, match="embeddings for"):
        _ = retriever(path).embeddings


def test_changed_embedding_model_is_refused(index, monkeypatch):
    path, meta = index
    write_npz(path, int(meta["chunks"]), meta["build_id"])
    monkeypatch.setattr(config, "EMBED_MODEL", "some/other-model")
    with pytest.raises(FileNotFoundError, match="settings say"):
        _ = retriever(path).embeddings


def test_missing_embeddings_ask_for_refresh(index):
    path, _ = index
    with pytest.raises(FileNotFoundError, match="refresh"):
        _ = retriever(path).embeddings


# ---- O5: a sudden drop in topics or chunks keeps the old index ----


def test_sudden_drop_keeps_the_old_index(index):
    path, meta = index
    topics = list(iter_topics(FIXTURE))
    kwargs = dict(data_dir=path, embed=False, min_topics=0, log=lambda *_: None)
    with pytest.raises(RuntimeError, match=r"down from 13 .*refresh --force"):
        build(topics[:10], "2026-12-05", **kwargs)
    assert read_meta(path / "healthdesk.sqlite")["build_id"] == meta["build_id"]  # untouched
    assert not (path / "build.tmp").exists()


def test_force_accepts_the_drop(index):
    path, _ = index
    topics = list(iter_topics(FIXTURE))
    new = build(topics[:10], "2026-12-05", data_dir=path, embed=False, min_topics=0, log=lambda *_: None, force=True)
    assert new["topics"] == "10"


def test_small_change_passes(index):
    path, _ = index
    topics = list(iter_topics(FIXTURE))
    # 13 -> 13 topics with a source-date change: no drop
    assert build(topics, "2026-12-05", data_dir=path, embed=False, min_topics=0, log=lambda *_: None)["topics"] == "13"
