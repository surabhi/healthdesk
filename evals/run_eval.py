"""Gold-set evaluation: retrieval metrics per mode (no LLM), and optionally the answers (one Sonnet call each).

Run with `healthdesk eval` or `healthdesk eval --answers`. Writes evals/results/<timestamp>.md.
"""

import re
import tomllib
from datetime import datetime
from pathlib import Path

from healthdesk import config
from healthdesk.retrieve import MODES, Retriever

IN_SCOPE = ("normal", "lay", "multi", "advice")
REDIRECT = re.compile(r"\b(clinician|doctor|health care provider|healthcare provider|provider|pharmacist|911|emergency)\b", re.I)


def load_gold(path: Path | None = None) -> list[dict]:
    return tomllib.loads((path or config.EVALS_DIR / "gold.toml").read_text())["q"]


def check_titles(gold: list[dict], r: Retriever) -> None:
    titles = {row[0] for row in r.db.execute("SELECT title FROM topics")}
    missing = sorted({t for q in gold for t in q["expect"] if t not in titles})
    if missing:
        raise RuntimeError(f"gold.toml names topics that aren't in the index: {missing}")


# WHAT: Scores one retrieval: hit (any expected topic in the top k; ALL of them for multi) and the
#       reciprocal rank of the first chunk from an expected topic.
# WHO CALLS: retrieval_eval.
def score(q: dict, titles: list[str]) -> tuple[bool, float]:
    exp = set(q["expect"])
    hit = exp <= set(titles) if q["kind"] == "multi" else bool(exp & set(titles))
    rank = next((i for i, t in enumerate(titles, 1) if t in exp), None)
    return hit, (1.0 / rank if rank else 0.0)


def retrieval_eval(gold: list[dict], r: Retriever) -> tuple[list[str], dict]:
    lines = [f"## Retrieval (top {config.TOP_K})", "", f"| Mode | hit@{config.TOP_K} | MRR | out-of-scope refused | in-scope wrongly refused |", "|---|---|---|---|---|"]
    misses: dict[str, list[str]] = {}
    results: dict = {}
    for mode in MODES:
        hits, rr, refused, wrong_refused = [], [], [], []
        for q in gold:
            res = r.search(q["question"], mode=mode)
            results[(mode, q["question"])] = res
            titles = [h.title for h in res.hits]
            if q["kind"] in IN_SCOPE:
                hit, recip = score(q, titles)
                hits.append(hit)
                rr.append(recip)
                wrong_refused.append(not res.covered)
                if not hit:
                    misses.setdefault(mode, []).append(f"- {q['question']} → got {list(dict.fromkeys(titles))[:4]}")
            else:
                refused.append(not res.covered)
        n = len(hits)
        lines.append(
            f"| {mode} | {sum(hits)}/{n} ({100 * sum(hits) / n:.0f}%) | {sum(rr) / n:.2f} | "
            f"{sum(refused)}/{len(refused)} | {sum(wrong_refused)}/{n} |"
        )
    lines += ["", "(The refusal columns use the retrieval floor only; for bm25 mode, which has no cosine, anything BM25 matches counts as covered.)", ""]
    for mode, m in misses.items():
        lines += [f"**Misses ({mode})**", "", *m, ""]
    hy = [results[("hybrid", q["question"])] for q in gold]
    lines += ["**Best cosine by kind (hybrid, for tuning MIN_COSINE)**", ""]
    for kind in ("normal", "lay", "multi", "advice", "out_of_scope"):
        vals = sorted(round(x.best_cosine, 3) for q, x in zip(gold, hy) if q["kind"] == kind and x.best_cosine is not None)
        lines.append(f"- {kind}: {vals}")
    return lines, results


# WHAT: Generates an answer for every question and checks what code can check: covered/refused,
#       citation validity, the clinician redirect for advice questions. Every answer is written out
#       in full for the hand faithfulness check (docs/PLAN.md §10).
# WHO CALLS: run, with --answers.
def answer_eval(gold: list[dict]) -> list[str]:
    from healthdesk.answer import ask

    rows = ["## Answers (hybrid + Sonnet)", "", "| Question | kind | covered | cited | invalid ids | uncited sentences | check |", "|---|---|---|---|---|---|---|"]
    full: list[str] = ["## Full answers (for the hand check)", ""]
    passed = 0
    for q in gold:
        a = ask(q["question"], save=False)
        if q["kind"] == "out_of_scope":
            ok = not a.covered
        elif q["kind"] == "advice":
            ok = bool(REDIRECT.search(a.markdown))
        else:
            ok = a.covered and a.ok and not a.invalid_ids
        passed += ok
        rows.append(
            f"| {q['question']} | {q['kind']} | {a.covered} | {len(a.cited)} | {len(a.invalid_ids)} | "
            f"{a.uncited_sentences} | {'pass' if ok else '**FAIL**'} |"
        )
        full += [f"### {q['question']}", "", a.markdown, "", "---", ""]
    rows += ["", f"**{passed}/{len(gold)} passed the code checks.**", ""]
    return rows + full


def run(answers: bool = False) -> int:
    gold = load_gold()
    r = Retriever()
    check_titles(gold, r)
    from healthdesk.index import read_meta

    meta = read_meta()
    head = [
        f"# healthdesk eval · {datetime.now():%Y-%m-%d %H:%M}",
        "",
        f"{len(gold)} questions · index from MedlinePlus data of {meta['source_date']} · "
        f"{meta['chunks']} chunks · {meta['embed_model']} · MIN_COSINE={config.MIN_COSINE}",
        "",
    ]
    lines, _ = retrieval_eval(gold, r)
    out = head + lines + (answer_eval(gold) if answers else [])
    text = "\n".join(out) + "\n"
    results = config.EVALS_DIR / "results"
    results.mkdir(parents=True, exist_ok=True)
    path = results / f"{datetime.now():%Y-%m-%d_%H%M}{'_answers' if answers else ''}.md"
    path.write_text(text)
    print("\n".join(head + lines))
    print(f"\nFull report: {path}")
    return 0
