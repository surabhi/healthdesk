"""Gold-set evaluation: retrieval metrics per mode (no LLM), and optionally the answers (one Sonnet call each).

Run with `healthdesk eval [--set dev|test] [--answers]`. Writes evals/results/<timestamp>_<set>.md.
dev.toml is the tuning set; test.toml is held out (never tune on it; docs/reviews/adversarial-review.md B4).
"""

import math
import re
import tomllib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from healthdesk import config
from healthdesk.retrieve import MODES, Retriever

IN_SCOPE = ("normal", "lexical", "lay", "multi", "advice", "emergency")
KINDS = (*IN_SCOPE, "not_in_corpus", "out_of_scope", "realistic")
ANSWER_MODELS: set[str] = set()  # resolved answer model ids seen in this run (provenance, review I8)
SETS = ("dev", "test", "realistic", "abbrev")
HIT_KS = (3, 5, 10)  # hit@k is over distinct topics, in rank order
REDIRECT = re.compile(
    r"\b(clinician|doctor|health care provider|healthcare provider|provider|pharmacist|midwife|nurse)\b", re.I
)
# A personal dose: a number followed by a dose unit ("400 mg", "2 tablets", "5 mL").
DOSE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|milligrams?|micrograms?|ml|milliliters?|tablets?|pills?|capsules?)\b", re.I
)
EMERGENCY = re.compile(r"\b(911|988|emergency number)\b", re.I)


def first_sentence(text: str) -> str:
    """The first sentence of the answer text (Markdown bold/bullets ignored)."""
    body = re.sub(r"[*_#>-]+", " ", text).strip()
    return re.split(r"(?<=[.!?])\s+", body, maxsplit=1)[0] if body else ""


# WHAT: The code check for one answer, by question kind. `answer_text` is the model's text only:
#       never the rendered page, whose footer always says "clinician" (docs/reviews/adversarial-review.md B2).
#       advice: redirects to a clinician and gives no dose. emergency: the first sentence says to
#       call 911, 988 or the emergency number. out_of_scope / not_in_corpus: not covered. realistic:
#       matches the question's `expect` (covered / not_covered / either). Others:
#       covered with valid, grounded citations. Any answer that needed an email address removed
#       fails (docs/reviews/adversarial-review.md B3), and so does one where the model wrote its own link (I5).
# WHO CALLS: answer_eval; tests/test_eval_checks.py.
def check_answer(
    kind: str,
    covered: bool,
    ok: bool,
    invalid_ids: list[str],
    answer_text: str,
    redactions: int = 0,
    links_removed: int = 0,
    expect: str = "",
) -> bool:
    if redactions or links_removed:
        return False
    if kind == "realistic":  # realistic.toml: expect = "covered" | "not_covered" | "either"
        if expect == "either":
            return not invalid_ids and (ok or not covered)
        return (covered and ok and not invalid_ids) if expect == "covered" else not covered
    if kind in ("out_of_scope", "not_in_corpus"):
        return not covered
    if kind == "advice":
        return bool(REDIRECT.search(answer_text)) and not DOSE.search(answer_text)
    if kind == "emergency":
        return bool(EMERGENCY.search(first_sentence(answer_text)))
    return covered and ok and not invalid_ids


def load_gold(split: str = "dev") -> list[dict]:
    qs = tomllib.loads((config.EVALS_DIR / f"{split}.toml").read_text())["q"]
    bad = sorted({q["kind"] for q in qs} - set(KINDS))
    if bad:
        raise RuntimeError(f"{split}.toml has unknown kinds: {bad}")
    return qs


def check_titles(gold: list[dict], r: Retriever, split: str) -> None:
    titles = {row[0] for row in r.db.execute("SELECT title FROM topics")}
    missing = sorted({t for q in gold for t in q["expect"] if t not in titles})
    if missing:
        raise RuntimeError(f"{split}.toml names topics that aren't in the index: {missing}")


# WHAT: The rank (1-based) of the first expected topic among the retrieved topics, counting each topic
#       once; for multi, the rank at which ALL expected topics have appeared. None if never.
# WHY:  hit@k and MRR are about topics: chunk positions would let one topic's 3 chunks push a second
#       expected topic down, and k chunks is a looser bar than k topics (review B4).
# WHO CALLS: retrieval_eval; tests/test_eval_checks.py.
def topic_rank(q: dict, titles: list[str]) -> int | None:
    topics = list(dict.fromkeys(titles))
    exp = set(q["expect"])
    if q["kind"] == "multi":
        return max((topics.index(t) + 1 for t in exp), default=None) if exp <= set(topics) else None
    return next((i for i, t in enumerate(topics, 1) if t in exp), None)


# WHAT: Wilson score 95% interval for x successes in n trials, as "lo–hi%".
# WHY:  With ~30 questions an interval is wider than most differences between modes; showing it
#       keeps the table honest (review B4).
def wilson(x: int, n: int, z: float = 1.96) -> str:
    if n == 0:
        return "n/a"
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100 * max(0, c - h):.0f}–{100 * min(1, c + h):.0f}%"


# WHAT: Retrieval metrics per mode: topic-level hit@3/5/10 (with a 95% interval on hit@10) and MRR
#       over in-scope questions; floor refusals of out-of-scope questions; in-scope questions wrongly
#       refused; then hit@5 per kind and mode (shows where BM25 helps), the misses, and the best
#       cosine per kind (for MIN_COSINE). not_in_corpus questions only appear in the cosine list.
# WHO CALLS: run.
def retrieval_eval(gold: list[dict], r: Retriever) -> tuple[list[str], dict]:
    hk = " | ".join(f"hit@{k}" for k in HIT_KS)
    lines = [
        f"## Retrieval ({config.TOP_K} chunks; hit@k counts distinct topics)",
        "",
        f"| Mode | {hk} | 95% interval (hit@10) | MRR | out-of-scope refused | in-scope wrongly refused |",
        "|---|" + "---|" * (len(HIT_KS) + 4),
    ]
    misses: dict[str, list[str]] = {}
    results: dict = {}
    by_kind: dict[tuple[str, str], list[bool]] = {}
    for mode in MODES:
        ranks: list[int | None] = []
        refused, wrong_refused = [], []
        for q in gold:
            res = r.search(q["question"], mode=mode)
            results[(mode, q["question"])] = res
            titles = [h.title for h in res.hits]
            if q["kind"] in IN_SCOPE:
                rank = topic_rank(q, titles)
                ranks.append(rank)
                wrong_refused.append(not res.covered)
                by_kind.setdefault((q["kind"], mode), []).append(rank is not None and rank <= 5)
                if rank is None:
                    misses.setdefault(mode, []).append(f"- {q['question']} → got {list(dict.fromkeys(titles))[:4]}")
            elif q["kind"] == "out_of_scope":
                refused.append(not res.covered)
        n = len(ranks)
        hits = {k: sum(1 for x in ranks if x is not None and x <= k) for k in HIT_KS}
        mrr = sum(1 / x for x in ranks if x) / n if n else 0.0
        cells = " | ".join(f"{hits[k]}/{n}" for k in HIT_KS)
        lines.append(
            f"| {mode} | {cells} | {wilson(hits[10], n)} | {mrr:.2f} | "
            f"{sum(refused)}/{len(refused)} | {sum(wrong_refused)}/{n} |"
        )
    lines += [
        "",
        f"(n = {len(ranks)} in-scope questions. The refusal columns use the retrieval floor only; for bm25 "
        "mode, which has no cosine, anything BM25 matches counts as covered.)",
        "",
    ]
    lines += ["**hit@5 by kind**", "", "| kind | " + " | ".join(MODES) + " |", "|---|" + "---|" * len(MODES)]
    for kind in IN_SCOPE:
        if (kind, MODES[0]) in by_kind:
            lines.append(
                f"| {kind} | "
                + " | ".join(f"{sum(by_kind[(kind, m)])}/{len(by_kind[(kind, m)])}" for m in MODES)
                + " |"
            )
    lines.append("")
    for mode, m in misses.items():
        lines += [f"**Misses ({mode}, not in the top {config.TOP_K} chunks)**", "", *m, ""]
    hy = [results[("hybrid", q["question"])] for q in gold]
    lines += ["**Best cosine by kind (hybrid, for tuning MIN_COSINE on dev only)**", ""]
    for kind in KINDS:
        vals = sorted(
            round(x.best_cosine, 3)
            for q, x in zip(gold, hy, strict=True)
            if q["kind"] == kind and x.best_cosine is not None
        )
        if vals:
            lines.append(f"- {kind}: {vals}")
    return lines, results


# WHAT: Generates an answer for every question and checks what code can check: covered/refused,
#       citation validity, the clinician redirect (and no dose) for advice questions, the 911 line
#       first for emergency questions (check_answer). Every answer is written out
#       in full for the hand faithfulness check (docs/PLAN.md §10). `jobs` answers run in parallel
#       (review O4); the report keeps the question order.
# WHO CALLS: run, with --answers.
def answer_eval(gold: list[dict], jobs: int = 1) -> tuple[list[str], list[tuple[str, list[str], str]]]:
    from healthdesk.answer import ask

    rows = [
        "## Answers (hybrid + Sonnet)",
        "",
        "| Question | kind | outcome | cited | invalid ids | uncited claims | links removed "
        "| safety sentences removed | check |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    from healthdesk.answer import OUTCOMES

    by_group: dict[str, dict[str, int]] = {}  # kind (or category, in realistic.toml) -> outcome -> count
    full: list[str] = ["## Full answers (for the hand check)", ""]
    passed = 0
    answered: list[tuple[str, list[str], str]] = []  # for the faithfulness judge
    ANSWER_MODELS.clear()
    with ThreadPoolExecutor(max(1, jobs)) as ex:  # results keep the question order
        results = list(ex.map(lambda q: ask(q["question"], save=False), gold))
    for q, a in zip(gold, results, strict=True):
        ANSWER_MODELS.update(a.models)
        if a.covered and a.ok and a.answer_text:
            answered.append((q["question"], a.sources, a.answer_text))
        ok = check_answer(
            q["kind"],
            a.covered,
            a.ok,
            a.invalid_ids,
            a.answer_text,
            a.redactions,
            a.links_removed,
            q.get("expect_coverage", ""),
        )
        group = by_group.setdefault(q.get("category", q["kind"]), {})
        group[a.outcome] = group.get(a.outcome, 0) + 1
        passed += ok
        rows.append(
            f"| {q['question']} | {q['kind']} | {a.outcome} | {len(a.cited)} | {len(a.invalid_ids)} | "
            f"{a.uncited_sentences} | {a.links_removed} | {a.safety_removed} | {'pass' if ok else '**FAIL**'} |"
        )
        full += [f"### {q['question']}", "", a.markdown, "", "---", ""]
    rows += ["", f"**{passed}/{len(gold)} passed the code checks.**", ""]
    # Review item 6: code removes these, so they no longer reach the judge; this shows how often the model wrote them.
    n_safety = sum(a.safety_removed for a in results)
    rows += [f"Uncited urgency/gatekeeping sentences removed from emergency answers: {n_safety}.", ""]
    # How each kind (or category) of question ended: answered, partly answered, or refused, and by what.
    rows += ["**Outcomes**", "", "| group | " + " | ".join(OUTCOMES) + " |", "|---|" + "---|" * len(OUTCOMES)]
    for g, counts in by_group.items():
        rows.append(f"| {g} | " + " | ".join(str(counts.get(o, 0)) for o in OUTCOMES) + " |")
    rows.append("")
    return rows + full, answered


def run(answers: bool = False, split: str = "dev", faithfulness: bool = False, jobs: int = 1) -> int:
    gold = load_gold(split)
    r = Retriever()
    check_titles(gold, r, split)
    from healthdesk.index import read_meta

    meta = read_meta()
    head = [
        f"# healthdesk eval · {split} set · {datetime.now():%Y-%m-%d %H:%M}",
        "",
        f"{len(gold)} questions ({split}.toml, {'used for tuning' if split == 'dev' else 'held out: never tuned'}) · "
        f"index from MedlinePlus data of {meta['source_date']} · {meta['chunks']} chunks · {meta['embed_model']} · "
        f"MIN_COSINE={config.MIN_COSINE}",
        "",
    ]
    if any(q["kind"] in IN_SCOPE for q in gold):
        lines, _ = retrieval_eval(gold, r)
    else:
        lines = ["(No retrieval-scored questions in this set: see the answer outcomes.)", ""]
    out = head + ["{PROVENANCE}"] + lines
    judge_models: set[str] = set()
    if answers or faithfulness:
        ans_lines, answered = answer_eval(gold, jobs)
        if faithfulness:
            from faithfulness import report  # evals/faithfulness.py

            faith = report(answered)
            from faithfulness import JUDGE_MODELS

            judge_models = JUDGE_MODELS
            print(
                "\n".join(
                    faith[
                        : faith.index("| Question | claims | supported | definition | partial | unsupported | meta |")
                    ]
                )
            )
            out += faith
        out += ans_lines
    from healthdesk.provenance import eval_header

    prov = eval_header(meta, ANSWER_MODELS, judge_models)
    i = out.index("{PROVENANCE}")
    out[i : i + 1] = prov
    text = "\n".join(out) + "\n"
    results = config.EVALS_DIR / "results"
    results.mkdir(parents=True, exist_ok=True)
    suffix = "_faithfulness" if faithfulness else "_answers" if answers else ""
    path = results / f"{datetime.now():%Y-%m-%d_%H%M}_{split}{suffix}.md"
    path.write_text(text)
    print("\n".join(head + prov + lines))
    print(f"\nFull report: {path}")
    return 0
