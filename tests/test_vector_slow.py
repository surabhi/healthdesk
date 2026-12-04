"""The vector path with real bge-small embeddings over the fixture topics (review O12).

Marked slow (~10 s, and the first run downloads the ~65 MB model into data/models/): it is skipped by
`make test` and CI; run it with `make test-slow`. The other tests build their index with embed=False."""

import pytest

from healthdesk.index import build
from healthdesk.parse import iter_topics
from healthdesk.retrieve import Retriever

from .conftest import FIXTURE

pytestmark = pytest.mark.slow


@pytest.fixture(scope="module")
def retriever(tmp_path_factory):
    d = tmp_path_factory.mktemp("vec")
    build(iter_topics(FIXTURE), "2026-12-04", data_dir=d, embed=True, min_topics=0, log=lambda *_: None)
    return Retriever(db_path=d / "healthdesk.sqlite", emb_path=d / "embeddings.npz")


@pytest.mark.parametrize(
    ("question", "topic"),
    [
        ("change of life", "Menopause"),  # an alias, no word shared with the title
        ("hot flashes and night sweats", "Menopause"),
        ("my blood sugar average over 3 months", "A1C"),
    ],
)
def test_vector_finds_the_topic_by_meaning(retriever, question, topic):
    r = retriever.search(question, mode="vector")
    assert topic in [h.title for h in r.hits[:3]]
    assert r.covered and r.best_cosine is not None and r.best_cosine >= 0.6
    assert all(h.vec_rank is not None and h.bm25_rank is None for h in r.hits)


def test_hybrid_fuses_both_rankings(retriever):
    r = retriever.search("hot flashes and night sweats")
    assert r.hits[0].title == "Menopause"
    assert any(h.bm25_rank and h.vec_rank for h in r.hits)


@pytest.mark.parametrize(
    "question", ["What is the price of crypto today?", "best career advice for software engineers"]
)
def test_off_topic_questions_fall_below_the_floor(retriever, question):
    r = retriever.search(question)
    assert not r.covered and r.best_cosine is not None and r.best_cosine < 0.5
