# Setup and usage

> Moved from the top-level README to keep it short.

## Setup

Needs Python 3.12 and the [Claude Code](https://docs.claude.com/en/docs/claude-code) CLI (`claude`), logged in to a Claude subscription. `search` and the retrieval eval work without it; `ask` and the answer evals don't. To see output without installing anything, read the [sample answers](sample-answers.md).

```bash
git clone https://github.com/surabhi/healthdesk.git && cd healthdesk
make install                      # = python3.12 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/healthdesk refresh      # ~6 min on an older Intel Mac (embedding is most of it); downloads ~5 MB data + ~65 MB model once
```

In a source checkout, the index and saved answers go in `data/` and `output/` next to `pyproject.toml`. From a normal (non-editable) install they go in `~/.local/share/healthdesk/` (or `$XDG_DATA_HOME/healthdesk`); set `HEALTHDESK_HOME` to choose another folder. `eval` needs a source checkout.

To reproduce the eval numbers exactly, install the pinned versions instead: `.venv/bin/pip install -r requirements.lock && .venv/bin/pip install -e . --no-deps`.

## Commands

```bash
.venv/bin/healthdesk ask "What are the symptoms of menopause?"     # answer on screen; nothing is saved
.venv/bin/healthdesk ask --save "..."                              # also save it in output/ (file named by time + hash)
.venv/bin/healthdesk search "change of life" -v                    # ranked chunks, no Claude call
.venv/bin/healthdesk eval                                          # retrieval metrics (no Claude)
.venv/bin/healthdesk eval --set test                               # held-out set (default: --set dev, the tuning set)
.venv/bin/healthdesk eval --set realistic --answers               # how much of an everyday question mix gets answered
.venv/bin/healthdesk eval --answers                                # + one Sonnet answer per question, 4 at a time (--jobs N)
.venv/bin/healthdesk eval --faithfulness                           # + answers, judged claim by claim (Haiku; ~3 min)
make eval-safety SAFETY_SET=safety2                                # the 911/988 detectors on held-out phrasings (one Haiku call each)
make check                                                         # ruff + mypy + unit tests (no network, no Claude), as CI runs
```

Run `refresh` now and then: MedlinePlus publishes new files Tuesday–Saturday, and answers warn when the index is more than 30 days old.
