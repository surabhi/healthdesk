"""Hybrid retrieval: BM25 (SQLite FTS5) + embedding cosine, fused with reciprocal rank fusion."""

import json
import re
import sqlite3
import threading
from collections.abc import Iterable
from functools import cached_property
from pathlib import Path

import numpy as np

from . import config
from .schemas import Hit, Retrieval

MODES = ("hybrid", "bm25", "vector")

STOPWORDS = set(
    """a about above after again all am an and any are as at be because been before being below between both
    but by can could did do does doing down during each few for from further had has have having he her here
    hers him his how i if in into is it its itself just me more most my no nor not now of off on once only or
    other our out over own same she should so some such than that the their them then there these they this
    those through to too under until up very was we were what when where which while who whom why will with
    would you your yours tell explain mean means meaning difference between vs versus""".split()
)


def fts_query(question: str) -> str | None:
    """Question -> an FTS5 OR-query of its content words (quoted, so FTS syntax in the text is inert)."""
    words = [w for w in re.findall(r"[a-z0-9]+", question.lower()) if w not in STOPWORDS and len(w) > 1]
    return " OR ".join(f'"{w}"' for w in dict.fromkeys(words)) or None


def rrf(rankings: list[list[int]], k: int = config.RRF_K) -> dict[int, float]:
    """Reciprocal rank fusion: each item scores sum(1 / (k + rank)) over the rankings it appears in."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return scores


def diverse_top(order: list[int], topic_of: dict[int, str], k: int, cap: int) -> list[int]:
    """Top k items, at most `cap` per topic on the first pass, then filled from the rest in order."""
    picked: list[int] = []
    per: dict[str, int] = {}
    for item in order:
        if len(picked) == k:
            break
        if per.get(topic_of[item], 0) < cap:
            picked.append(item)
            per[topic_of[item]] = per.get(topic_of[item], 0) + 1
    for item in order:
        if len(picked) == k:
            break
        if item not in picked:
            picked.append(item)
    return picked


# WHAT: True for an alias that can rescue a question at the retrieval floor: a multi-word name
#       ("change of life", "the clap") or an acronym with 2+ capitals ("PCOS", "AFib", "HbA1C").
# WHY:  Single-word aliases are often everyday English or street slang ("Crypto", "Battery", "Period",
#       "Horse", "Grass", "Crack"), so matching them let off-topic questions skip the floor
#       (docs/reviews/adversarial-review.md B1). Single-word medical terms don't need the rescue: the
#       embedding already scores them above MIN_COSINE.
# WHO CALLS: Retriever.names.
def strong_alias(name: str) -> bool:
    return " " in name.strip() or sum(c.isupper() for c in name) >= 2


# An abbreviation defined in parentheses in the corpus: "estimated glomerular filtration rate (eGFR)".
ABBR_DEF = re.compile(r"\(([A-Za-z][A-Za-z0-9-]{1,9})\)")
WORD = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")


# WHAT: The abbreviations the corpus defines in parentheses (2+ capitals, as strong_alias), minus any
#       the corpus also uses as a lowercase word ("ALL", "ART", "PET", "SAD": ordinary English).
# WHY:  Review item 5: "What is eGFR?" scored cosine 0.58 and was refused, although Diabetes and
#       Kidney Disease defines eGFR. A bare abbreviation gives the embedding little to go on, but a
#       term MedlinePlus itself defines is as much a name as a topic title, so it gets the same rescue.
# WHO CALLS: Retriever.abbreviations.
def defined_abbreviations(texts: Iterable[str]) -> set[str]:
    found: set[str] = set()
    lower_words: set[str] = set()
    for text in texts:
        found.update(m for m in ABBR_DEF.findall(text) if sum(c.isupper() for c in m) >= 2)
        lower_words.update(re.findall(r"\b[a-z][a-z0-9-]*\b", text))
    return {a for a in found if a.lower() not in lower_words}


# WHAT: The words of the question that are one of `abbreviations`: any case for 4+ characters
#       ("egfr"), exact case for 2-3 ("MAC" but not "mac", "ER" but not "er").
# WHY:  Short abbreviations collide with everyday words and names (a Mac, -er verbs); long ones rarely do.
# WHO CALLS: Retriever.abbreviation_match.
def find_abbreviations(question: str, abbreviations: set[str]) -> list[str]:
    long_ = {a.lower() for a in abbreviations if len(a) >= 4}
    short = {a for a in abbreviations if len(a) < 4}
    return [w for w in WORD.findall(question) if w.lower() in long_ or w in short]


# WHAT: The retrieval floor: is this question covered well enough to call Claude?
# WHY:  The best cosine decides (MIN_COSINE). A topic-name match only rescues a question in the
#       band just below it (TITLE_RESCUE_MIN_COSINE), never overrides a low score: in that band,
#       slang names like "the clap" (0.575) are real questions; far below it, a name in the question
#       is a coincidence. With no embeddings (bm25 mode), any BM25 match counts.
# WHO CALLS: Retriever.search.
def passes_floor(best_cosine: float | None, title_match: bool, bm25_found: bool) -> bool:
    if best_cosine is None:
        return bm25_found
    if best_cosine >= config.MIN_COSINE:
        return True
    return title_match and best_cosine >= config.TITLE_RESCUE_MIN_COSINE


class Retriever:
    """Loads the index lazily; one instance answers many queries (used by ask, search and eval).

    Thread-safe: the read-only SQLite connection may be used from any thread, and `lock` serialises
    searches and other DB reads, so the eval can run its Claude calls in parallel while the cheap
    retrieval steps take turns (docs/reviews/adversarial-review.md O4)."""

    def __init__(self, db_path: Path | None = None, emb_path: Path | None = None) -> None:
        self.db_path = db_path or config.DB_PATH
        self.emb_path = emb_path or config.EMB_PATH
        if not self.db_path.exists():
            raise FileNotFoundError("No index yet. Run `healthdesk refresh` first.")
        self.db = sqlite3.connect(f"{self.db_path.resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()

    # WHAT: The embedding matrix, after checking it belongs to this index.
    # WHY:  Row i must be chunk rowid i+1. A refresh that crashed between swapping the two files, an
    #       old-format file, or a change of EMBED_MODEL would otherwise rank the wrong chunks silently
    #       (docs/reviews/adversarial-review.md I9). Any mismatch asks for a refresh instead.
    @cached_property
    def embeddings(self) -> np.ndarray:
        if not self.emb_path.exists():
            raise FileNotFoundError("No embeddings in the index (or an old index format). Run `healthdesk refresh`.")
        meta = dict(self.db.execute("SELECT key, value FROM meta"))
        with np.load(self.emb_path) as z:
            vectors, build_id = z["vectors"], str(z["build_id"])
        n_chunks = self.db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        problems = []
        if build_id != meta.get("build_id"):
            problems.append("the embeddings come from a different build than the database")
        if vectors.shape[0] != n_chunks:
            problems.append(f"{vectors.shape[0]} embeddings for {n_chunks} chunks")
        if meta.get("embed_model") != config.EMBED_MODEL:
            problems.append(f"the index used {meta.get('embed_model')!r}, settings say {config.EMBED_MODEL!r}")
        if problems:
            raise FileNotFoundError(f"The index doesn't match ({'; '.join(problems)}). Run `healthdesk refresh`.")
        return vectors

    @cached_property
    def model(self):
        from .index import _embedder

        return _embedder()

    @cached_property
    def names(self) -> list[tuple[str, str]]:
        """(lowercased topic title or strong alias, topic_id), longest first, for title_match."""
        out = []
        for r in self.db.execute("SELECT id, title, also_called, see_refs FROM topics"):
            aliases = [*json.loads(r["also_called"]), *json.loads(r["see_refs"])]
            for name in [r["title"], *(a for a in aliases if strong_alias(a))]:
                if len(name) >= 4:
                    out.append((name.lower(), r["id"]))
        return sorted(out, key=lambda x: -len(x[0]))

    @cached_property
    def abbreviations(self) -> set[str]:
        """The abbreviations this index defines (defined_abbreviations), for abbreviation_match."""
        return defined_abbreviations(t for (t,) in self.db.execute("SELECT text FROM chunks"))

    def title_match(self, question: str) -> bool:
        q = f" {re.sub(r'[^a-z0-9]+', ' ', question.lower())} "
        return any(f" {re.sub(r'[^a-z0-9]+', ' ', n).strip()} " in q for n, _ in self.names)

    # WHAT: True if the question uses an abbreviation the corpus defines, and one chunk containing that
    #       abbreviation also contains every other content word of the question.
    # WHY:  Review item 5 ("What is eGFR?", cosine 0.58). The co-occurrence test keeps out questions
    #       that borrow a medical abbreviation for something else ("What is PANDAS in Python?",
    #       "What is a PPO in sales?", cosine 0.54-0.58): "python" and "sales" never appear with them.
    #       Tuned on dev.toml and scratch probes; checked on the held-out evals/abbrev.toml.
    # WHO CALLS: Retriever._search, as a name match for passes_floor.
    def abbreviation_match(self, question: str) -> bool:
        found = find_abbreviations(question, self.abbreviations)
        if not found:
            return False
        stems = {a.lower() for a in found}
        others = [w for w in (fts_query(question) or "").split(" OR ") if w.strip('"') not in stems]
        for a in dict.fromkeys(stems):
            q = " AND ".join([f'"{a}"', *others])
            if self.db.execute("SELECT 1 FROM chunks_fts WHERE chunks_fts MATCH ? LIMIT 1", (q,)).fetchone():
                return True
        return False

    def bm25(self, question: str, n: int = config.CANDIDATES) -> list[int]:
        q = fts_query(question)
        if not q:
            return []
        rows = self.db.execute(
            # weights: title 4, aliases 2, body 1 (bm25() is lower-is-better)
            "SELECT rowid FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts, 4.0, 2.0, 1.0) LIMIT ?",
            (q, n),
        )
        return [r[0] for r in rows]

    def vector(self, question: str, n: int = config.CANDIDATES) -> tuple[list[int], dict[int, float]]:
        qv = np.array(next(iter(self.model.embed([config.QUERY_PREFIX + question]))), dtype=np.float32)
        qv /= np.linalg.norm(qv)
        sims = self.embeddings @ qv
        top = np.argsort(-sims)[:n]
        rowids = [int(i) + 1 for i in top]  # embeddings row i = chunk rowid i+1 (see index.build)
        return rowids, {int(i) + 1: float(sims[i]) for i in top}

    def _hits(self, rowids: list[int]) -> dict[int, sqlite3.Row]:
        marks = ",".join("?" * len(rowids))
        rows = self.db.execute(
            f"SELECT c.rowid, c.chunk_id, c.topic_id, c.section, c.text, t.title, t.url "
            f"FROM chunks c JOIN topics t ON t.id = c.topic_id WHERE c.rowid IN ({marks})",
            rowids,
        )
        return {r["rowid"]: r for r in rows}

    # WHAT: The top-k chunks for a question in one of three modes, plus the retrieval-floor decision.
    # WHY:  bm25 and vector modes exist for the ablation in `healthdesk eval`; ask always uses hybrid.
    #       The floor (docs/PLAN.md §7, passes_floor): a question is "covered" if the best cosine
    #       reaches MIN_COSINE, or it names a topic (title, strong alias or defined abbreviation) and the cosine reaches
    #       TITLE_RESCUE_MIN_COSINE; otherwise ask answers "not covered" without calling Claude.
    # WHO CALLS: answer.ask, main.cmd_search, evals.
    def search(self, question: str, mode: str = "hybrid", k: int = config.TOP_K) -> Retrieval:
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        with self.lock:
            return self._search(question, mode, k)

    def _search(self, question: str, mode: str, k: int) -> Retrieval:
        b = self.bm25(question) if mode in ("hybrid", "bm25") else []
        v, cos = self.vector(question) if mode in ("hybrid", "vector") else ([], {})
        scores = rrf([r for r in (b, v) if r])
        order = sorted(scores, key=lambda i: -scores[i])
        rows = self._hits(order) if order else {}
        picked = diverse_top(order, {i: rows[i]["topic_id"] for i in order}, k, config.PER_TOPIC_CAP)
        hits = [
            Hit(
                chunk_id=rows[i]["chunk_id"],
                topic_id=rows[i]["topic_id"],
                title=rows[i]["title"],
                url=rows[i]["url"],
                section=rows[i]["section"],
                text=rows[i]["text"],
                bm25_rank=b.index(i) + 1 if i in b else None,
                vec_rank=v.index(i) + 1 if i in v else None,
                cosine=cos.get(i),
                score=scores[i],
            )
            for i in picked
        ]
        best = max(cos.values()) if cos else None
        tm = self.title_match(question) or self.abbreviation_match(question)
        covered = bool(hits) and passes_floor(best, tm, bool(b))
        return Retrieval(query=question, mode=mode, hits=hits, best_cosine=best, title_match=tm, covered=covered)
