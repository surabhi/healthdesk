import pytest

from healthdesk.index import build, read_meta
from healthdesk.retrieve import Retriever, diverse_top, fts_query, rrf

from .conftest import FIXTURE
from healthdesk.parse import iter_topics


@pytest.fixture(scope="module")
def retriever(tmp_path_factory):
    d = tmp_path_factory.mktemp("index")
    build(iter_topics(FIXTURE), "2026-12-04", data_dir=d, embed=False, min_topics=0, log=lambda *_: None)
    return Retriever(db_path=d / "healthdesk.sqlite", emb_path=d / "embeddings.npy")


def test_meta(retriever):
    meta = read_meta(retriever.db_path)
    assert meta["topics"] == "13" and meta["source_date"] == "2026-12-04"


def test_bm25_finds_topic_by_alias(retriever):
    r = retriever.search("what is PCOS?", mode="bm25")
    assert r.hits[0].title == "Polycystic Ovary Syndrome"
    assert r.title_match and r.covered


def test_bm25_per_topic_cap(retriever):
    r = retriever.search("diabetes symptoms", mode="bm25", k=4)
    titles = [h.title for h in r.hits]
    assert max(titles.count(t) for t in titles) <= 2


def test_fts_query_is_safe():
    assert fts_query('what is "NEAR(x)" AND OR* menopause') == '"near" OR "menopause"'
    assert fts_query("what is it?") is None


def test_rrf_and_diversity():
    s = rrf([[1, 2, 3], [3, 1]], k=60)
    assert s[1] > s[3] > s[2]
    assert diverse_top([1, 2, 3, 4], {1: "a", 2: "a", 3: "a", 4: "b"}, k=3, cap=2) == [1, 2, 4]
    assert diverse_top([1, 2, 3], {1: "a", 2: "a", 3: "a"}, k=3, cap=2) == [1, 2, 3]
