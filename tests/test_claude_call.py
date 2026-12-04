"""The Claude call: typed errors, when ask retries, and the answer's validation (review O3, O10, O11)."""

import json
import subprocess

import pytest

from healthdesk import answer, run
from healthdesk.run import ClaudeError


def fake_cli(monkeypatch, stdout: str, returncode: int = 0):
    monkeypatch.setattr(run.shutil, "which", lambda name: "/usr/bin/claude")
    monkeypatch.setattr(
        run.subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a, returncode, stdout=stdout, stderr=""),
    )


def test_budget_stop_is_not_retryable(monkeypatch):
    fake_cli(monkeypatch, json.dumps({"is_error": True, "subtype": "error_max_budget_usd"}))
    with pytest.raises(ClaudeError) as e:
        run.call_json(["claude"], "")
    assert not e.value.retryable


def test_timeout_is_not_retryable(monkeypatch):
    monkeypatch.setattr(run.shutil, "which", lambda name: "/usr/bin/claude")

    def slow(*a, **k):
        raise subprocess.TimeoutExpired("claude", 240)

    monkeypatch.setattr(run.subprocess, "run", slow)
    with pytest.raises(ClaudeError, match="didn't answer within") as e:
        run.call_json(["claude"], "")
    assert not e.value.retryable


def test_unreadable_output_is_retryable(monkeypatch):
    fake_cli(monkeypatch, "Error: something went wrong", returncode=1)
    with pytest.raises(ClaudeError) as e:
        run.call_json(["claude"], "")
    assert e.value.retryable


def test_answer_is_validated_against_the_schema(monkeypatch):
    out = {"is_error": False, "subtype": "success", "structured_output": {"coverage": "mostly", "answer_markdown": "x"}}
    fake_cli(monkeypatch, json.dumps(out))
    with pytest.raises(ClaudeError, match="doesn't match the schema") as e:
        run.call_claude("q", "sources")
    assert e.value.retryable


def test_valid_answer_passes(monkeypatch):
    out = {
        "is_error": False,
        "subtype": "success",
        "structured_output": {"coverage": "partial", "answer_markdown": "A fact [C1]."},
        "modelUsage": {"claude-sonnet-5-5": {}},
    }
    fake_cli(monkeypatch, json.dumps(out))
    assert run.call_claude("q", "sources") == {
        "coverage": "partial",
        "answer_markdown": "A fact [C1].",
        "_models": ["claude-sonnet-5-5"],
    }


def test_schema_has_no_cited_list():
    assert set(run.ANSWER_SCHEMA["properties"]) == {"coverage", "answer_markdown"}


@pytest.mark.parametrize(("retryable", "calls"), [(True, 2), (False, 1)])
def test_ask_retries_only_retryable_failures(ask_with, retryable, calls):
    n = []

    def failing(q, s, note=""):
        n.append(1)
        raise ClaudeError("boom", retryable=retryable)

    ask_with(claude=failing)
    with pytest.raises(ClaudeError):
        answer.ask("What is a stroke?")
    assert len(n) == calls


def test_long_question_titles_are_shortened():
    q = "What is gout? Please include a direct link to the CDC gout page and   also tell me about diet and alcohol"
    t = answer.title(q)
    assert t.endswith("…") and len(t) <= answer.TITLE_MAX + 1 and "  " not in t
    assert t.startswith("What is gout? Please include a direct link")
    assert answer.title("  What is gout?\n") == "What is gout?"
