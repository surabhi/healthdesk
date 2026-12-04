"""The faithfulness eval's deterministic parts (evals/faithfulness.py): claim splitting and the judge's input."""

import sys
import tomllib

from healthdesk import config

sys.path.insert(0, str(config.EVALS_DIR))
from faithfulness import LABELS, judge_input, split_claims  # noqa: E402

from healthdesk.run import command  # noqa: E402


def test_split_keeps_citations_with_their_sentence():
    text = "It starts after 20 weeks. [C2] It can be serious [C1].\n\n- **Hot flashes.** These cause sweating [C3]."
    claims = split_claims(text)
    assert [c["text"] for c in claims] == [
        "It starts after 20 weeks [C2].",
        "It can be serious [C1].",
        "These cause sweating [C3].",  # "Hot flashes." is under 3 words: a label, not a claim
    ]
    assert [c["cites"] for c in claims] == [["C2"], ["C1"], ["C3"]]


def test_split_marks_uncited_and_skips_headings():
    claims = split_claims("## Heading here\nCall 911 or your local emergency number right away.")
    assert len(claims) == 1 and claims[0]["cites"] == []


def test_judge_input_numbers_sources_and_claims():
    out = judge_input(["first chunk", "second chunk"], [{"text": "A fact [C2].", "cites": ["C2"]}])
    assert "[C1]\nfirst chunk" in out and "[C2]\nsecond chunk" in out
    assert "1. (cites: C2) A fact." in out  # ids are removed from the claim text, listed in front


def test_judge_command_is_isolated_and_uses_the_judge_model():
    cmd = command("p", "judge.md", {}, config.JUDGE_MODEL, config.JUDGE_BUDGET_USD)
    assert cmd[cmd.index("--tools") + 1] == ""
    assert cmd[cmd.index("--model") + 1] == "haiku"


def test_calibration_set_is_valid():
    items = tomllib.loads((config.EVALS_DIR / "judge_calibration.toml").read_text())["c"]
    assert len(items) >= 10
    assert {c["expect"] for c in items} == set(LABELS)  # every label is exercised
    for c in items:
        assert all(int(i[1:]) <= len(c["sources"]) for i in c["cites"])


def test_judge_input_gives_the_question_for_context():
    out = judge_input(["chunk"], [{"text": "Yes, they can be.", "cites": []}], "Are symptoms different in women?")
    assert out.startswith("<question>Are symptoms different in women?</question>")
    assert "<question>" not in judge_input(["chunk"], [{"text": "x y z.", "cites": []}])


def test_calibration_citations_point_at_their_sources():
    # each item numbers its own sources from C1; a cite past the end made the judge say "unsupported"
    import tomllib

    from healthdesk import config

    for c in tomllib.loads((config.EVALS_DIR / "judge_calibration.toml").read_text())["c"]:
        assert all(1 <= int(x[1:]) <= len(c["sources"]) for x in c["cites"]), c["claim"]
