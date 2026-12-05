"""Emergency/crisis detection and the safety line in every ask() path (docs/reviews/adversarial-review.md I3)."""

import pytest

from healthdesk import answer
from healthdesk.safety import CRISIS_LINE, EMERGENCY_LINE, detect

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


# ---- the safety line in ask() (retrieval and Claude mocked: see conftest.ask_with) ----


def test_banner_leads_an_answered_emergency(ask_with):
    notes = []
    ask_with(
        claude=lambda q, s, note="": (
            notes.append(note) or {"coverage": "full", "answer_markdown": "A stroke is a medical emergency [C1]."}
        )
    )
    a = answer.ask("My mom's face is drooping and her speech is slurred", save=False)
    assert a.safety == "emergency" and a.answer_text.startswith(EMERGENCY_LINE)
    assert "don't repeat it" in notes[0]  # the model is told the banner is already there


def test_banner_survives_the_retrieval_floor(ask_with):
    ask_with(covered=False)
    a = answer.ask("I've been thinking about ending my life", save=False)
    assert not a.covered and a.answer_text.startswith(CRISIS_LINE)


def test_banner_survives_claude_failing(ask_with):
    def boom(q, s, note=""):
        raise RuntimeError("claude -p failed (exit 1): network")

    ask_with(claude=boom)
    a = answer.ask("My throat is swelling after a bee sting and I can't breathe", save=False)
    assert a.answer_text.startswith(EMERGENCY_LINE) and not a.ok


def test_no_banner_and_failure_raises_for_normal_questions(ask_with):
    def boom(q, s, note=""):
        raise RuntimeError("claude -p failed (exit 1): network")

    ask_with(claude=boom)
    with pytest.raises(RuntimeError):
        answer.ask("What is a stroke?", save=False)


def test_not_covered_always_mentions_911(ask_with):
    ask_with(covered=False)
    a = answer.ask("What is the price of crypto today?", save=False)
    assert a.safety is None and "911" in a.answer_text


# ---- review item 6: urgency/gatekeeping the model adds to emergency answers ----
def test_strip_added_safety_removes_the_sentences_the_judge_flagged():
    from healthdesk.safety import strip_added_safety

    # real sentences from the 2026-12-04 eval answers
    text = (
        "Chest pain does not always mean a heart attack, but some causes are serious [C1]. "
        "Only a health care provider can work out the cause.\n\n"
        "- Bell's palsy can also cause a drooping face [C2]. Only a health care provider can do that, "
        "so don't wait to find out.\n"
        "- Do not drive yourself."
    )
    out, n = strip_added_safety(text)
    assert n == 3
    assert out == (
        "Chest pain does not always mean a heart attack, but some causes are serious [C1].\n\n"
        "- Bell's palsy can also cause a drooping face [C2]."
    )


def test_strip_added_safety_keeps_sourced_and_ordinary_sentences():
    from healthdesk.safety import strip_added_safety

    text = (
        "Don't wait to call 911 if you have stroke signs [C1]. "  # cited: the sources say it
        "Ask a doctor about your own situation. "  # an allowed redirect (rule 1b)
        "A doctor can tell you what is causing it."
    )
    assert strip_added_safety(text) == (text, 0)


def test_emergency_answer_drops_added_safety_but_ordinary_answer_keeps_it(ask_with):
    said = "A stroke is a medical emergency [C1]. Only a health care provider can tell, so don't wait."
    ask_with(claude=lambda q, s, note="": {"coverage": "full", "answer_markdown": said})
    a = answer.ask("My mom's face is drooping and her speech is slurred", save=False)
    assert a.safety == "emergency" and a.safety_removed == 1
    assert "Only a health care provider" not in a.answer_text and a.answer_text.startswith(EMERGENCY_LINE)
    b = answer.ask("What is a stroke?", save=False)  # no emergency: nothing is removed
    assert b.safety_removed == 0 and "Only a health care provider" in b.answer_text


def test_strip_added_safety_catches_the_needs_to_variant():
    from healthdesk.safety import strip_added_safety

    out, n = strip_added_safety(
        "Chest pain has many causes [C1]. A doctor or other health care provider needs to work that out."
    )
    assert n == 1 and out == "Chest pain has many causes [C1]."


# ---- review item 7: the Haiku classifier, combined with the regex ----
def test_combine_either_can_trigger_and_crisis_wins():
    from healthdesk.safety import combine

    assert combine(None, None) is None
    assert combine(None, "emergency") == "emergency" and combine("emergency", None) == "emergency"
    assert combine("emergency", "crisis") == "crisis" and combine("crisis", None) == "crisis"
    assert combine("emergency", "failed") == "emergency" and combine(None, "failed") is None


def test_classifier_catches_what_the_regex_misses(ask_with, monkeypatch):
    from healthdesk import safety

    monkeypatch.setattr(safety, "classify", lambda q: "crisis")
    ask_with()
    a = answer.ask("I don't see any point in living anymore", save=False)
    assert detect("I don't see any point in living anymore") is None  # the regex alone misses it
    assert a.safety == "crisis" and a.answer_text.startswith(CRISIS_LINE)


def test_classifier_failure_leaves_the_regex_in_charge(monkeypatch):
    from healthdesk import run, safety

    def boom(*a, **k):
        raise run.ClaudeError("down")

    monkeypatch.undo()  # the real classify, with call_json failing
    monkeypatch.setattr(run, "call_json", boom)
    assert safety.classify("my baby is choking") == "failed"
    assert safety.combine(detect("I have chest pain right now"), "failed") == "emergency"
