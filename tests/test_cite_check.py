import pytest

from healthdesk.cite_check import check, is_meta, normalise_citations, split_claims


def test_valid_invalid_and_normalised():
    rep = check("A1C measures blood sugar [C1, C9]. It is a blood test [C2].", {"C1", "C2"})
    assert rep.valid == ["C1", "C2"]
    assert rep.invalid == ["C9"]
    assert rep.text == "A1C measures blood sugar [C1]. It is a blood test [C2]."
    assert rep.uncited_sentences == 0


@pytest.mark.parametrize(
    "raw, want",
    [
        ("[C1, C2]", "[C1][C2]"),
        ("[C1; C2]", "[C1][C2]"),
        ("[C1 C2]", "[C1][C2]"),
        ("[c1]", "[C1]"),
        ("(C3)", "[C3]"),
        ("[C1-C3]", "[C1][C2][C3]"),
        ("[C1–C3]", "[C1][C2][C3]"),
        ("[C2 - 4]", "[C2][C3][C4]"),
        ("[C1 and C4]", "[C1][C4]"),
    ],
)
def test_other_citation_formats_are_normalised(raw, want):
    # Before review I4 these passed through as plain text: not validated, not linked, not counted.
    assert normalise_citations(f"A fact {raw}.") == f"A fact {want}."


def test_ordinary_brackets_are_left_alone():
    text = "Vitamin C (an antioxidant) and CO2 (carbon dioxide) [see below] (2 doses)."
    assert normalise_citations(text) == text


def test_range_with_an_unknown_id_is_caught():
    rep = check("Facts here [C1–C12].", {f"C{i}" for i in range(1, 11)})
    assert rep.invalid == ["C11", "C12"] and len(rep.valid) == 10


def test_citation_after_the_period_stays_with_its_sentence():
    rep = check("It starts after 20 weeks of pregnancy. [C2] It can be serious for the baby [C1].", {"C1", "C2"})
    assert rep.uncited_sentences == 0
    assert [c["cites"] for c in split_claims(rep.text)] == [["C2"], ["C1"]]


def test_meta_sentences_are_not_counted_as_uncited():
    text = (
        "The sources don't cover treatment for this condition at all. "
        "Ask a doctor or pharmacist about your own situation and options. "
        "Call 911 or your local emergency number right away if this is happening. "
        "This sentence states a health fact with no citation at all."
    )
    assert check(text, {"C1"}).uncited_sentences == 1
    assert is_meta("Talk to your health care provider about it [C2].")
    assert not is_meta("Gout is a common type of inflammatory arthritis [C1].")


def test_counts_uncited_sentences_only_when_long():
    rep = check("- Short one.\n- This sentence has no citation at all here. Another cited fact is here [C1].", {"C1"})
    assert rep.uncited_sentences == 1


def test_all_invalid_leaves_no_valid():
    rep = check("Made up [C7].", {"C1"})
    assert rep.valid == [] and rep.invalid == ["C7"] and rep.text == "Made up."


def test_links_the_model_writes_are_removed():
    # Review I5: every real link comes from the index, so links in the model's text are removed and counted.
    rep = check(
        "See the [CDC gout page](https://www.cdc.gov/arthritis/gout) for more [C1]. "
        "Or visit https://example.com/gout or www.example.org today [C1].",
        {"C1"},
    )
    assert rep.links_removed == 3
    assert "http" not in rep.text and "www." not in rep.text and "](" not in rep.text
    assert "CDC gout page" in rep.text and rep.valid == ["C1"]


def test_citations_are_not_mistaken_for_links():
    rep = check("A fact [C1](and an aside).", {"C1"})
    assert rep.links_removed == 0 and rep.valid == ["C1"]


def test_bold_subheadings_are_not_claims():
    # review item 8: "**Type 1 diabetes**" was counted (and judged) as a claim
    text = (
        "**Type 1 diabetes**\n- **How they differ:**\n**Causes:** The exact cause is unknown [C1].\n"
        "**If this is happening now, call 911 or your local emergency number right away.**"
    )
    assert [c["text"] for c in split_claims(text)] == [
        "Causes: The exact cause is unknown [C1].",
        "If this is happening now, call 911 or your local emergency number right away.",
    ]
