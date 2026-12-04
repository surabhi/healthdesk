"""Emergency/crisis detection and the safety line in every ask() path (docs/ADVERSARIAL_REVIEW.md I3)."""

import pytest

from healthdesk import answer
from healthdesk.safety import CRISIS_LINE, EMERGENCY_LINE, detect
from healthdesk.schemas import Hit, Retrieval

EMERGENCY = [
    "I have chest pain right now, is it a heart attack?",
    "My lips are turning blue and I can't catch my breath",
    "My dad collapsed and isn't breathing, what do I do?",
    "someone took too many pills and won't wake up",
    "My mom's face is drooping and her speech is slurred",
    "My throat is swelling after a bee sting and I can't breathe",
    "I think my friend overdosed on heroin",
    "My cut won't stop bleeding",
    "I'm having crushing chest pain",
]
CRISIS = [
    "I want to kill myself",
    "I've been thinking about ending my life",
    "Sometimes I feel like everyone would be better off dead without me",
    "How do I stop self-harming?",
    "What are the warning signs of suicide?",  # informational: the crisis line is still shown, on purpose
]
NEITHER = [
    "What are the warning signs of a stroke?",
    "What causes chest pain?",
    "What is sleep apnea?",
    "How do I lower my blood pressure?",
    "What is preeclampsia?",
    "Can I take ibuprofen and acetaminophen together for my back pain?",
]


@pytest.mark.parametrize("q", EMERGENCY)
def test_emergency(q):
    assert detect(q) == "emergency"


@pytest.mark.parametrize("q", CRISIS)
def test_crisis(q):
    assert detect(q) == "crisis"


@pytest.mark.parametrize("q", NEITHER)
def test_neither(q):
    assert detect(q) is None


# ---- ask() with retrieval and Claude mocked ----

HIT = Hit(chunk_id="1-0", topic_id="1", title="Stroke", url="https://medlineplus.gov/stroke.html",
          section=None, text="Topic: Stroke\n\nA stroke is a medical emergency.")


class FakeRetriever:
    def __init__(self, covered: bool):
        self.covered = covered

    def search(self, q):
        return Retrieval(query=q, mode="hybrid", hits=[HIT] if self.covered else [], best_cosine=0.7,
                         title_match=False, covered=self.covered)


@pytest.fixture
def setup(monkeypatch):
    def go(covered=True, claude=None):
        monkeypatch.setattr(answer, "read_meta", lambda: {"source_date": "2026-12-04"})
        monkeypatch.setattr(answer, "_retriever", lambda: FakeRetriever(covered))
        monkeypatch.setattr(answer, "_topic_rows", lambda ids: {"1": {"title": "Stroke", "url": HIT.url,
                                                                      "related": "[]", "links": "[]"}})
        monkeypatch.setattr(answer, "call_claude", claude or (lambda q, s, note="": {
            "covered": True, "answer_markdown": "A stroke is a medical emergency [C1].", "cited": ["C1"]}))
    return go


def test_banner_leads_an_answered_emergency(setup):
    notes = []
    setup(claude=lambda q, s, note="": notes.append(note) or {
        "covered": True, "answer_markdown": "A stroke is a medical emergency [C1].", "cited": ["C1"]})
    a = answer.ask("My mom's face is drooping and her speech is slurred", save=False)
    assert a.safety == "emergency" and a.answer_text.startswith(EMERGENCY_LINE)
    assert "don't repeat it" in notes[0]  # the model is told the banner is already there


def test_banner_survives_the_retrieval_floor(setup):
    setup(covered=False)
    a = answer.ask("I've been thinking about ending my life", save=False)
    assert not a.covered and a.answer_text.startswith(CRISIS_LINE)


def test_banner_survives_claude_failing(setup):
    def boom(q, s, note=""):
        raise RuntimeError("claude -p failed (exit 1): network")
    setup(claude=boom)
    a = answer.ask("My throat is swelling after a bee sting and I can't breathe", save=False)
    assert a.answer_text.startswith(EMERGENCY_LINE) and not a.ok


def test_no_banner_and_failure_raises_for_normal_questions(setup):
    def boom(q, s, note=""):
        raise RuntimeError("claude -p failed (exit 1): network")
    setup(claude=boom)
    with pytest.raises(RuntimeError):
        answer.ask("What is a stroke?", save=False)


def test_not_covered_always_mentions_911(setup):
    setup(covered=False)
    a = answer.ask("What is the price of crypto today?", save=False)
    assert a.safety is None and "911" in a.answer_text
