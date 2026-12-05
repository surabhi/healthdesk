"""Paths and tunable settings, in one place."""

import os
from importlib.resources import files
from pathlib import Path

_SOURCE_ROOT = Path(__file__).resolve().parents[2]


# WHAT: The folder for everything healthdesk writes (index, raw downloads, saved answers):
#       HEALTHDESK_HOME if set; else the source checkout when running from one (an editable install,
#       where data/ sits next to pyproject.toml); else a per-user data folder.
# WHY:  ROOT used to be parents[2] only, which under a normal `pip install` is site-packages/.., not a
#       place to write to (docs/reviews/adversarial-review.md O7). One folder keeps the data easy to find and delete.
def _root() -> Path:
    if home := os.environ.get("HEALTHDESK_HOME"):
        return Path(home)
    if (_SOURCE_ROOT / "pyproject.toml").exists() and (_SOURCE_ROOT / "src" / "healthdesk").is_dir():
        return _SOURCE_ROOT
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "healthdesk"


ROOT = _root()
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
MODELS_DIR = DATA_DIR / "models"
DB_PATH = DATA_DIR / "healthdesk.sqlite"
# Vectors plus the build id of the index they belong to (np.savez); see index.build and Retriever.
EMB_PATH = DATA_DIR / "embeddings.npz"
OUTPUT_DIR = ROOT / "output"
# The prompts ship inside the package, so they are found from any kind of install (review O7).
PROMPTS_DIR = files("healthdesk") / "prompts"
EVALS_DIR = _SOURCE_ROOT / "evals"  # the eval suite runs from a source checkout only

# Source
XML_INDEX_URL = "https://medlineplus.gov/xml.html"
ZIP_URL = "https://medlineplus.gov/xml/mplus_topics_compressed_{date}.zip"
KEEP_RAW = 2  # raw zips kept on disk

# Index
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
# bge v1.5 recommends this prefix on queries (not on passages) for retrieval.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
MIN_TOPICS = 900  # index sanity gate: MedlinePlus has ~1,000 English topics
MAX_DROP = 0.05  # refresh fails if topics or chunks fall by more than this vs the current index (review O5)
CHUNK_MAX_WORDS = 300  # ~400 tokens; bge-small truncates at 512 tokens
CHUNK_MIN_WORDS = 60  # smaller sections are merged with the next one
CHUNK_OVERLAP_WORDS = 40  # carried over when a long section is split

# Retrieval
CANDIDATES = 50  # per retriever, before fusion (30 dropped "Common Cold" for a cold-vs-flu question; see eval)
TOP_K = 10  # chunks sent to the model (8 with a per-topic cap of 3 dropped "Common Cold"; see eval)
PER_TOPIC_CAP = 3  # first pass: at most this many chunks per topic (2 dropped the PMS treatment section; see eval)
RRF_K = 60  # standard reciprocal rank fusion constant
# Below this best cosine similarity (and with no strong title match) the question is treated as
# not covered and Claude is not called. Tuned on evals/dev.toml (see docs/PLAN.md §10).
MIN_COSINE = 0.60
# A question that names a topic title or a multi-word/acronym alias is still covered down to this
# cosine. Slang like "the clap" scores 0.575; off-topic questions with an alias word score 0.46-0.55
# (docs/reviews/adversarial-review.md B1), but only single-word aliases collided, and those no longer match.
TITLE_RESCUE_MIN_COSINE = 0.50

# Answer
ANSWER_MODEL = "sonnet"
MAX_BUDGET_USD = "0.50"  # per claude -p call
CLAUDE_TIMEOUT_S = 240
# Safety classifier (review item 7): a Haiku call per question, alongside the regex in safety.py
SAFETY_MODEL = "haiku"
SAFETY_BUDGET_USD = "0.10"
SAFETY_TIMEOUT_S = 30  # after this, the regex alone decides
# Faithfulness judge (eval only, never at ask time; docs/reviews/adversarial-review.md I1)
JUDGE_MODEL = "haiku"
JUDGE_BUDGET_USD = "0.20"  # per judge call
JUDGE_WORKERS = 4  # judge calls run in parallel (they don't touch the index)
ANSWER_WORKERS = 4  # eval answers run in parallel (`eval --jobs`); the Retriever is thread-safe (review O4)
STALE_DAYS = 30
