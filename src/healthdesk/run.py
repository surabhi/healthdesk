"""The one place healthdesk calls Claude: a headless `claude -p` session with no tools."""

import json
import os
import shutil
import subprocess

from pydantic import ValidationError

from . import config
from .schemas import Answer


class ClaudeError(RuntimeError):
    """A failed `claude -p` call. `retryable` is False when an identical second call can't help: the
    CLI is missing, the call timed out (a retry would double a 240 s wait), or the budget cap stopped
    it (docs/reviews/adversarial-review.md O3). Unreadable or invalid replies and API errors are retryable."""

    def __init__(self, message: str, retryable: bool = True) -> None:
        super().__init__(message)
        self.retryable = retryable


ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "coverage": {"type": "string", "enum": ["full", "partial", "none"]},
        "answer_markdown": {"type": "string"},
    },
    # No `cited` list: the citations are read from the answer text itself (cite_check), so a separate
    # list only cost output tokens (docs/reviews/adversarial-review.md O10).
    "required": ["coverage", "answer_markdown"],
    "additionalProperties": False,
}


# WHAT: The `claude -p` command line for one structured call: a prompt, a system prompt from
#       src/healthdesk/prompts/, a JSON schema for the reply, a model and a budget.
# WHY:  --tools "" gives the model no tools at all: it can only read what we send (the retrieved
#       sources), which is the point of grounded generation. --strict-mcp-config with no --mcp-config
#       loads no MCP servers; --setting-sources project stops the user's own settings, hooks and
#       CLAUDE.md from changing the answer; --system-prompt replaces most of Claude Code's default
#       prompt. NOT fully hermetic: the CLI still adds an agent preamble, an environment block (cwd,
#       OS, date, git) and the account email (docs/reviews/adversarial-review.md B3); --bare would drop them
#       but needs ANTHROPIC_API_KEY, which the subscription rule forbids. --json-schema makes the reply
#       machine-checkable; --max-budget-usd caps one call; --no-session-persistence keeps these
#       one-off sessions out of the session history.
# WHO CALLS: build_command (the answerer), call_json (also used by the eval's faithfulness judge).
def command(prompt: str, system_name: str, schema: dict, model: str, budget: str) -> list[str]:
    system = (config.PROMPTS_DIR / system_name).read_text()
    return [
        "claude",
        "-p",
        prompt,
        "--model",
        model,
        "--system-prompt",
        system,
        "--tools",
        "",
        "--strict-mcp-config",
        "--setting-sources",
        "project",
        "--permission-mode",
        "dontAsk",
        "--no-session-persistence",
        "--output-format",
        "json",
        "--json-schema",
        json.dumps(schema),
        "--max-budget-usd",
        budget,
    ]


def build_command(question: str, model: str = config.ANSWER_MODEL, note: str = "") -> list[str]:
    """The answerer's command: answerer.md, ANSWER_SCHEMA, Sonnet. `note` is extra guidance from
    code (the safety banner, safety.MODEL_NOTE), added after the question."""
    prompt = f"Question: {question}\n\nAnswer it using only the sources on stdin." + (f"\n\n{note}" if note else "")
    return command(prompt, "answerer.md", ANSWER_SCHEMA, model, config.MAX_BUDGET_USD)


# WHAT: Runs one command with `stdin` as input and returns the structured output dict, plus
#       "_models": the resolved model ids from the CLI's `modelUsage`.
# WHY:  ANTHROPIC_API_KEY is removed from the environment so the CLI uses the user's Claude
#       subscription login, never API billing (a project-wide rule). Raises ClaudeError (a
#       RuntimeError) with a short reason on any failure, which main prints without a traceback.
# WHO CALLS: call_claude; evals/faithfulness.py.
def call_json(cmd: list[str], stdin: str, timeout: int = config.CLAUDE_TIMEOUT_S) -> dict:
    if not shutil.which("claude"):
        raise ClaudeError("The `claude` command isn't installed or isn't on PATH.", retryable=False)
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    try:
        proc = subprocess.run(
            cmd,
            input=stdin,
            capture_output=True,
            text=True,
            env=env,
            cwd=config.ROOT,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise ClaudeError(f"Claude didn't answer within {timeout}s.", retryable=False) from None
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        msg = (proc.stderr or proc.stdout).strip()[:300]
        raise ClaudeError(f"claude -p failed (exit {proc.returncode}): {msg}") from None
    if out.get("is_error") or out.get("subtype") != "success" or "structured_output" not in out:
        raise ClaudeError(
            f"claude -p didn't return an answer: {out.get('subtype')} {str(out.get('result', ''))[:200]}",
            retryable=out.get("subtype") != "error_max_budget_usd",
        )
    # The model ids that actually answered: "--model sonnet" is a floating alias, so results record
    # the resolved id (e.g. claude-sonnet-5-5) to stay reproducible (docs/reviews/adversarial-review.md I8).
    return {**out["structured_output"], "_models": sorted((out.get("modelUsage") or {}).keys())}


def call_claude(question: str, sources: str, model: str = config.ANSWER_MODEL, note: str = "") -> dict:
    """One grounded answer: the question in the prompt, the sources on stdin, the reply validated with
    schemas.Answer (review O10). Returns the Answer fields plus "_models". Used by answer.ask."""
    out = call_json(build_command(question, model, note), sources)
    try:
        answer = Answer.model_validate({k: v for k, v in out.items() if k != "_models"})
    except ValidationError as exc:
        raise ClaudeError(f"claude -p returned an answer that doesn't match the schema: {exc}") from None
    return {**answer.model_dump(), "_models": out["_models"]}
