import pytest

from healthdesk import config
from healthdesk.index import build, read_meta
from healthdesk.parse import iter_topics
from healthdesk.retrieve import (
    Retriever,
    defined_abbreviations,
    diverse_top,
    find_abbreviations,
    fts_query,
    passes_floor,
    rrf,
    strong_alias,
)

from .conftest import FIXTURE


@pytest.fixture(scope="module")
def retriever(tmp_path_factory):
    d = tmp_path_factory.mktemp("index")
    build(iter_topics(FIXTURE), "2026-12-04", data_dir=d, embed=False, min_topics=0, log=lambda *_: None)
    return Retriever(db_path=d / "healthdesk.sqlite", emb_path=d / "embeddings.npz")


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


def test_strong_alias():
    # multi-word names and acronyms can rescue a question; single everyday/slang words can't (review B1)
    assert strong_alias("PCOS") and strong_alias("AFib") and strong_alias("Change of life")
    assert not strong_alias("Crypto") and not strong_alias("Period") and not strong_alias("Horse")


def test_weak_alias_is_not_a_title_match(retriever):
    assert retriever.title_match("what is pcos") is True  # acronym alias
    assert retriever.title_match("what happens during the change of life") is True  # multi-word alias
    assert retriever.title_match("what is grippe") is False  # single-word alias of Flu
    assert retriever.title_match("tell me about migraine") is True  # a topic title always counts


def test_floor():
    lo, mid, hi = config.TITLE_RESCUE_MIN_COSINE - 0.01, config.TITLE_RESCUE_MIN_COSINE + 0.01, config.MIN_COSINE
    assert passes_floor(hi, False, True)
    assert passes_floor(mid, True, True) and not passes_floor(mid, False, True)
    assert not passes_floor(lo, True, True)  # a name match no longer overrides a low cosine
    assert passes_floor(None, False, True) and not passes_floor(None, True, False)


def test_retriever_works_from_many_threads(retriever):
    # Review O4: the connection used to work only in the thread that made it (ProgrammingError).
    from concurrent.futures import ThreadPoolExecutor

    questions = ["what is PCOS?", "A1C test", "menopause symptoms", "stroke signs"] * 5
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(lambda q: retriever.search(q, mode="bm25"), questions))
    assert [r.query for r in results] == questions
    assert results[0].hits[0].title == "Polycystic Ovary Syndrome"


def test_retriever_opens_the_index_read_only(retriever):
    import sqlite3

    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        retriever.db.execute("DELETE FROM topics")


def test_defined_abbreviations():
    # Review item 5: abbreviations defined in parentheses, except ones the text also uses as a word
    texts = [
        "Kidney tests include an estimated glomerular filtration rate (eGFR) blood test.",
        "Acute lymphoblastic leukemia (ALL) is a cancer.",
        "Treat all of them.",
    ]
    assert defined_abbreviations(texts) == {"eGFR"}


def test_find_abbreviations_case_rule():
    abbrs = {"eGFR", "MAC", "ER"}
    assert find_abbreviations("what is egfr", abbrs) == ["egfr"]  # 4+ characters: any case
    assert find_abbreviations("How do I find my MAC address?", abbrs) == ["MAC"]
    assert find_abbreviations("how do i reset my mac", abbrs) == []  # 2-3 characters: exact case
    assert find_abbreviations("conjugating er verbs", abbrs) == []


def test_abbreviation_match_needs_the_rest_of_the_question_in_context(retriever):
    assert "FPG" in retriever.abbreviations and "CGM" in retriever.abbreviations
    assert retriever.abbreviation_match("What is FPG?")
    assert retriever.abbreviation_match("what is a CGM for diabetes")  # "diabetes" appears with CGM
    assert not retriever.abbreviation_match("What is a CGM in Python?")  # "python" never does
    assert not retriever.abbreviation_match("What is diabetes?")  # no abbreviation at all
