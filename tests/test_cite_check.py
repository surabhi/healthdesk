from healthdesk.cite_check import check


def test_valid_invalid_and_normalised():
    rep = check("A1C measures blood sugar [C1, C9]. It is a blood test [C2].", {"C1", "C2"})
    assert rep.valid == ["C1", "C2"]
    assert rep.invalid == ["C9"]
    assert rep.text == "A1C measures blood sugar [C1]. It is a blood test [C2]."
    assert rep.uncited_sentences == 0


def test_counts_uncited_sentences_only_when_long():
    rep = check("- Short one.\n- This sentence has no citation at all here. Another cited fact is here [C1].", {"C1"})
    assert rep.uncited_sentences == 1


def test_all_invalid_leaves_no_valid():
    rep = check("Made up [C7].", {"C1"})
    assert rep.valid == [] and rep.invalid == ["C7"] and rep.text == "Made up."
