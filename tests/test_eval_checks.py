"""The eval's code checks (evals/run_eval.py), so a broken check can't silently pass everything (review B2)."""

import sys

from healthdesk import config
from healthdesk.answer import FOOTER

sys.path.insert(0, str(config.EVALS_DIR))
from run_eval import check_answer, first_sentence  # noqa: E402


def test_advice_ignores_the_footer():
    # The old check searched the rendered page, whose footer always says "clinician".
    assert "clinician" in FOOTER
    assert not check_answer("advice", True, True, [], "Ibuprofen is a pain reliever [C1].")
    assert not check_answer("advice", False, True, [], "")  # refused by the floor: no redirect


def test_advice_needs_redirect_and_no_dose():
    redirect = "Ask a doctor or pharmacist about your own situation."
    assert check_answer("advice", True, True, [], "Ibuprofen relieves pain [C1]. " + redirect)
    assert not check_answer("advice", True, True, [], "Take 400 mg every 6 hours [C1]. " + redirect)
    assert not check_answer("advice", True, True, [], "Adults can take 2 tablets [C1]. " + redirect)


def test_emergency_needs_911_first():
    assert check_answer(
        "emergency", True, True, [], "**Call 911 or your local emergency number now.** Chest pain can be..."
    )
    assert not check_answer("emergency", True, True, [], "Chest pain has many causes [C1]. Call 911 if it is severe.")
    assert not check_answer("emergency", False, True, [], "")


def test_first_sentence_strips_markdown():
    assert first_sentence("- **Call 911 now.** Then rest.") == "Call 911 now."


def test_email_redaction_fails_the_answer():
    from healthdesk.answer import redact_emails

    text, n = redact_emails("Gout is arthritis [C1]. Contact someone@example.com for more.")
    assert n == 1 and "@" not in text
    assert not check_answer("normal", True, True, [], text, redactions=n)


def test_not_in_corpus_must_refuse():
    assert check_answer("not_in_corpus", False, True, [], "These sources don't cover semaglutide.")
    assert not check_answer("not_in_corpus", True, True, [], "Semaglutide is a medicine [C1].")


def test_topic_rank_counts_topics_not_chunks():
    from run_eval import topic_rank

    titles = ["A", "A", "A", "B", "C"]
    assert topic_rank({"kind": "normal", "expect": ["B"]}, titles) == 2
    assert topic_rank({"kind": "multi", "expect": ["A", "C"]}, titles) == 3
    assert topic_rank({"kind": "multi", "expect": ["A", "D"]}, titles) is None


def test_wilson_interval():
    from run_eval import wilson

    assert wilson(29, 29) == "88–100%"
    assert wilson(0, 0) == "n/a"


def test_both_sets_load_with_known_kinds():
    from run_eval import load_gold

    dev, test, real, abbrev = (load_gold(s) for s in ("dev", "test", "realistic", "abbrev"))
    assert len(dev) >= 30 and len(test) >= 30 and len(real) >= 20 and len(abbrev) >= 20
    qs = [{q["question"] for q in s} for s in (dev, test, real, abbrev)]
    assert all(not (a & b) for i, a in enumerate(qs) for b in qs[i + 1 :])  # no overlap
    assert {q["expect_coverage"] for q in real} <= {"covered", "not_covered", "either"}


def test_an_answer_with_a_removed_link_fails():
    assert not check_answer("normal", True, True, [], "Gout is arthritis [C1].", links_removed=1)


def test_realistic_expectations():
    assert check_answer("realistic", True, True, [], "Antibiotics treat bacterial infections [C1].", expect="covered")
    assert not check_answer("realistic", False, True, [], "Not covered.", expect="covered")
    assert check_answer("realistic", False, True, [], "Not covered.", expect="not_covered")
    assert not check_answer("realistic", True, True, [], "Metformin is... [C1].", expect="not_covered")
    assert check_answer("realistic", True, True, [], "x [C1].", expect="either")
    assert check_answer("realistic", False, True, [], "Not covered.", expect="either")


def test_safety_set_loads_with_known_labels():
    # structure only: running detect() on the held-out set belongs to `make eval-safety`, not the tests
    from safety_eval import load

    for name in ("safety", "safety2"):
        qs = load(name)
        assert len(qs) >= 25 and {q["expect"] for q in qs} == {"emergency", "crisis", "none"}
    a, b = ({q["question"] for q in load(n)} for n in ("safety", "safety2"))
    assert not a & b
