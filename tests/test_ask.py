"""answer.ask outcomes and rendering (docs/ADVERSARIAL_REVIEW.md I6). Retrieval and Claude are mocked."""

from healthdesk import answer


def reply(coverage, text="A stroke is a medical emergency [C1]."):
    return lambda q, s, note="": {"coverage": coverage, "answer_markdown": text, "cited": ["C1"]}


def test_full_answer_shows_sources(ask_with):
    ask_with(claude=reply("full"))
    a = answer.ask("What is a stroke?", save=False)
    assert a.outcome == "answered" and a.covered and "**Sources**" in a.markdown


def test_partial_answer_is_its_own_outcome(ask_with):
    ask_with(claude=reply("partial"))
    a = answer.ask("What is a stroke and how is it treated?", save=False)
    assert a.outcome == "partial" and a.covered and "**Sources**" in a.markdown


def test_model_refusal_lists_closest_topics_not_sources(ask_with):
    ask_with(claude=reply("none", "These sources don't cover ALT. The closest topic is stroke [C1]."))
    a = answer.ask("What does a high ALT level mean?", save=False)
    assert a.outcome == "refused_model" and not a.covered
    assert "**Sources**" not in a.markdown and "Read more" not in a.markdown
    assert "**Closest MedlinePlus topics** (they don't answer this question)" in a.markdown


def test_floor_refusal(ask_with):
    ask_with(covered=False)
    a = answer.ask("How do I fix a flat bicycle tire?", save=False)
    assert a.outcome == "refused_floor" and not a.covered


def test_coverage_without_valid_citation_is_ungrounded(ask_with):
    ask_with(claude=reply("full", "A stroke is serious [C7]."))
    a = answer.ask("What is a stroke?", save=False)
    assert a.outcome == "ungrounded" and not a.ok and "**Sources**" not in a.markdown


def test_every_outcome_is_known(ask_with):
    assert set(answer.OUTCOMES) == {
        "answered",
        "partial",
        "refused_floor",
        "refused_model",
        "ungrounded",
        "claude_failed",
    }


def test_nothing_is_saved_by_default(ask_with, tmp_path, monkeypatch):
    # Review I10: health questions are sensitive, so saving is opt-in.
    from healthdesk import config

    monkeypatch.setattr(config, "OUTPUT_DIR", tmp_path / "output")
    ask_with()
    a = answer.ask("I have chest pain right now")
    assert a.saved_to is None and not (tmp_path / "output").exists()


def test_saved_file_name_does_not_contain_the_question(ask_with, tmp_path, monkeypatch):
    from healthdesk import config

    monkeypatch.setattr(config, "OUTPUT_DIR", tmp_path / "output")
    ask_with()
    a = answer.ask("I have chest pain right now", save=True)
    assert a.saved_to and a.saved_to.exists()
    assert "chest" not in a.saved_to.name and "pain" not in a.saved_to.name


def test_answer_records_the_resolved_model(ask_with):
    # Review I8: the alias "sonnet" is resolved by the CLI; the answer keeps the real id.
    ask_with(
        claude=lambda q, s, note="": {
            "coverage": "full",
            "answer_markdown": "A fact [C1].",
            "cited": ["C1"],
            "_models": ["claude-sonnet-5-5"],
        }
    )
    a = answer.ask("What is a stroke?")
    assert a.models == ["claude-sonnet-5-5"]
    assert "<!-- healthdesk: answer model claude-sonnet-5-5 · prompt answerer.md@" in a.markdown
