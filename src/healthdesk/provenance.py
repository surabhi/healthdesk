"""What produced a result: model ids, prompt versions, index build and package versions.

Added for docs/reviews/adversarial-review.md I8: "--model sonnet" is a floating alias and nothing recorded which
model, prompt or embedding package made an answer or an eval, so numbers couldn't be reproduced.
"""

import hashlib
import shutil
import subprocess
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version

from . import config


def prompt_hash(name: str) -> str:
    """First 10 hex chars of the SHA-256 of src/healthdesk/prompts/<name>: changes whenever the prompt changes."""
    return hashlib.sha256((config.PROMPTS_DIR / name).read_bytes()).hexdigest()[:10]


def package_version(name: str) -> str:
    try:
        return version(name)
    except PackageNotFoundError:
        return "not installed"


@lru_cache(maxsize=1)
def claude_cli_version() -> str:
    if not shutil.which("claude"):
        return "not installed"
    try:
        out = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=20).stdout
        return out.strip().split()[0] if out.strip() else "unknown"
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"


# WHAT: One line naming everything that shaped an answer, as an HTML comment (invisible when rendered).
# WHO CALLS: answer.ask (appended to every answer's Markdown).
def answer_stamp(models: list[str], meta: dict) -> str:
    return (
        f"<!-- healthdesk: answer model {', '.join(models) or config.ANSWER_MODEL + ' (alias, not resolved)'} · "
        f"prompt answerer.md@{prompt_hash('answerer.md')} · MedlinePlus data {meta.get('source_date', '?')} "
        f"(index built {meta.get('built_at', '?')}) · embeddings {meta.get('embed_model', '?')} "
        f"(fastembed {meta.get('fastembed_version', '?')}) -->"
    )


# WHAT: The provenance block at the top of an eval report.
# WHO CALLS: evals/run_eval.py.
def eval_header(meta: dict, answer_models: set[str], judge_models: set[str]) -> list[str]:
    return [
        "| Provenance | |",
        "|---|---|",
        f"| Answer model | {', '.join(sorted(answer_models)) or 'no answers run'} (alias `{config.ANSWER_MODEL}`) |",
        f"| Judge model | {', '.join(sorted(judge_models)) or 'no judge run'} (alias `{config.JUDGE_MODEL}`) |",
        f"| Prompts | answerer.md@{prompt_hash('answerer.md')}, judge.md@{prompt_hash('judge.md')} |",
        f"| Index | MedlinePlus data {meta.get('source_date')}, built {meta.get('built_at')}, "
        f"{meta.get('chunks')} chunks |",
        f"| Embeddings | {meta.get('embed_model')} via fastembed {meta.get('fastembed_version', '?')} "
        f"(installed now: {package_version('fastembed')}) |",
        f"| claude CLI | {claude_cli_version()} |",
        "",
    ]
