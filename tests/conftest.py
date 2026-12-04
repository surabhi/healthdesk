from pathlib import Path

import pytest

from healthdesk import answer
from healthdesk.parse import iter_topics
from healthdesk.schemas import Hit, Retrieval

FIXTURE = Path(__file__).parent / "fixtures" / "mini_topics.xml"


@pytest.fixture(autouse=True)
def no_safety_classifier(monkeypatch):
    """Tests never call Claude: the Haiku safety classifier abstains, so the regex alone decides.
    Tests of the classifier itself patch it again."""
    from healthdesk import safety

    monkeypatch.setattr(safety, "classify", lambda q: None)


@pytest.fixture(scope="session")
def topics():
    return list(iter_topics(FIXTURE))


@pytest.fixture(scope="session")
def by_title(topics):
    return {t.title: t for t in topics}


# ---- ask() with retrieval and Claude mocked (tests/test_safety.py, tests/test_ask.py) ----

HIT = Hit(
    chunk_id="1-0",
    topic_id="1",
    title="Stroke",
    url="https://medlineplus.gov/stroke.html",
    section=None,
    text="Topic: Stroke\n\nA stroke is a medical emergency.",
)


class FakeRetriever:
    def __init__(self, covered: bool):
        self.covered = covered

    def search(self, q):
        return Retrieval(
            query=q,
            mode="hybrid",
            hits=[HIT] if self.covered else [],
            best_cosine=0.7,
            title_match=False,
            covered=self.covered,
        )


@pytest.fixture
def ask_with(monkeypatch):
    """ask_with(covered=..., claude=...) patches answer.ask's dependencies: a one-hit fake retriever and
    a fake call_claude (default: a full, cited answer)."""

    def go(covered=True, claude=None):
        monkeypatch.setattr(answer, "read_meta", lambda: {"source_date": "2026-12-04"})
        monkeypatch.setattr(answer, "_retriever", lambda: FakeRetriever(covered))
        monkeypatch.setattr(
            answer,
            "_topic_rows",
            lambda ids: {"1": {"title": "Stroke", "url": HIT.url, "related": "[]", "links": "[]"}},
        )
        monkeypatch.setattr(
            answer,
            "call_claude",
            claude
            or (
                lambda q, s, note="": {
                    "coverage": "full",
                    "answer_markdown": "A stroke is a medical emergency [C1].",
                }
            ),
        )

    return go
