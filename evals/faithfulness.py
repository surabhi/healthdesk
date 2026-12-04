"""Faithfulness eval: does each claim in an answer follow from the sources it cites?

Code splits an answer into claims; one `claude -p` judge call (Haiku, no tools, prompts/judge.md)
labels every claim supported / partial / unsupported / meta. Cited claims are judged only against
their cited chunks; uncited claims against all the chunks the answerer saw. The judge first runs on
evals/judge_calibration.toml (claims with known labels), so every report says how far to trust it.

Eval only: never called by `healthdesk ask`. Added for docs/ADVERSARIAL_REVIEW.md I1.
"""

import re
import tomllib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from healthdesk import config
from healthdesk.run import call_json, command

LABELS = ("supported", "definition", "partial", "unsupported", "meta")
CITE = re.compile(r"\[(C\d+)\]")
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "n": {"type": "integer"},
                    "label": {"type": "string", "enum": list(LABELS)},
                    "unsupported_part": {"type": "string"},
                },
                "required": ["n", "label", "unsupported_part"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["verdicts"],
    "additionalProperties": False,
}


# WHAT: Splits an answer into claims: one per sentence or list item, each with the ids it cites.
# WHY:  Deterministic splitting (not an LLM) keeps the claim list the same between judge runs.
#       Citations written after the period ("... months). [C2]") are moved inside first, so they
#       stay with their own sentence; headings and fragments under 3 words are skipped.
# WHO CALLS: judge_answer; tests/test_faithfulness.py.
def split_claims(answer: str) -> list[dict]:
    text = re.sub(r"([.!?])\s*((?:\[C\d+\])+)", r" \2\1", answer)
    claims = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        line = re.sub(r"^(?:[-*]|\d+\.)\s+", "", line).replace("**", "")
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(])", line):
            s = s.strip()
            if len(s.split()) >= 3:
                claims.append({"text": s, "cites": list(dict.fromkeys(CITE.findall(s)))})
    return claims


def judge_input(sources: list[str], claims: list[dict]) -> str:
    """The judge's stdin: the numbered sources, then the numbered claims with their citations."""
    parts = ["<sources>"]
    for i, text in enumerate(sources, 1):
        parts += [f"[C{i}]", text, ""]
    parts += ["</sources>", "", "<claims>"]
    for i, c in enumerate(claims, 1):
        cites = ", ".join(c["cites"]) or "none"
        claim = re.sub(r"\s+([.!?,;:])", r"\1", CITE.sub("", c["text"])).strip()
        parts.append(f"{i}. (cites: {cites}) {claim}")
    parts.append("</claims>")
    return "\n".join(parts)


# WHAT: Judges every claim in one answer with one Haiku call; returns the claims with a label added.
# WHY:  One call per answer (not per claim) keeps the cost to ~1 small call per question. The reply
#       is checked against the claim list so a skipped or renumbered verdict fails loudly.
# WHO CALLS: judge_many, calibrate.
def judge_answer(sources: list[str], claims: list[dict]) -> list[dict]:
    if not claims:
        return []
    cmd = command(
        f"Judge the {len(claims)} claims on stdin against their sources.",
        "judge.md", JUDGE_SCHEMA, config.JUDGE_MODEL, config.JUDGE_BUDGET_USD,
    )
    verdicts = call_json(cmd, judge_input(sources, claims))["verdicts"]
    if [v["n"] for v in verdicts] != list(range(1, len(claims) + 1)):
        raise RuntimeError(f"the judge returned verdicts {[v['n'] for v in verdicts]} for {len(claims)} claims")
    return [{**c, "label": v["label"], "unsupported_part": v["unsupported_part"]} for c, v in zip(claims, verdicts)]


def judge_many(items: list[tuple[list[str], list[dict]]]) -> list[list[dict] | str]:
    """Judges many answers in parallel; a failed judge call becomes its error message."""
    def one(item):
        try:
            return judge_answer(*item)
        except RuntimeError as exc:
            return f"judge failed: {exc}"

    with ThreadPoolExecutor(config.JUDGE_WORKERS) as ex:
        return list(ex.map(one, items))


# WHAT: Runs the judge on the calibration set and returns report lines and the agreement count.
# WHY:  A judge score means little without knowing how often the judge is right (review I1).
# WHO CALLS: report.
def calibrate() -> tuple[list[str], int, int]:
    items = tomllib.loads((config.EVALS_DIR / "judge_calibration.toml").read_text())["c"]
    claims = [[{"text": c["claim"], "cites": c["cites"]}] for c in items]
    results = judge_many([(c["sources"], cl) for c, cl in zip(items, claims)])
    agree = 0
    wrong = []
    for c, res in zip(items, results):
        got = res if isinstance(res, str) else res[0]["label"]
        if got == c["expect"]:
            agree += 1
        else:
            wrong.append(f"- expected {c['expect']}, got {got}: {c['claim']}")
    lines = [f"**Judge calibration:** {agree}/{len(items)} agree with the expected labels "
             f"(evals/judge_calibration.toml).", ""] + (wrong + [""] if wrong else [])
    return lines, agree, len(items)


def _pct(x: int, n: int) -> str:
    return f"{x}/{n} ({100 * x / n:.0f}%)" if n else "0/0"


# WHAT: The faithfulness section of the eval report for answered questions.
#       Factual claims = all claims not labelled meta. Reports:
#       - supported (including allowed bracketed definitions, prompt rule 1a) / partial / unsupported
#         share of factual claims;
#       - cited claims supported by the chunks they cite (citation precision);
#       - uncited factual claims, split into "supported anyway" and "outside knowledge";
#       - a per-question table and every partial/unsupported claim, for the hand check.
# WHO CALLS: evals/run_eval.py with --faithfulness.
def report(answered: list[tuple[str, list[str], str]]) -> list[str]:
    """answered: (question, the sources sent as C1.., the model's answer text) for covered answers."""
    lines = ["## Faithfulness (judge: claude -p " + config.JUDGE_MODEL + ", eval only)", ""]
    cal_lines, _, _ = calibrate()
    lines += cal_lines
    splits = [split_claims(text) for _, _, text in answered]
    judged = judge_many([(src, cl) for (_, src, _), cl in zip(answered, splits)])
    totals: Counter = Counter()
    cited_total = cited_ok = uncited_total = uncited_ok = 0
    rows = ["| Question | claims | supported | definition | partial | unsupported | meta |", "|---|---|---|---|---|---|---|"]
    flagged: list[str] = []
    failed = 0
    for (q, _, _), res in zip(answered, judged):
        if isinstance(res, str):
            failed += 1
            rows.append(f"| {q} | {res} | | | | | |")
            continue
        c = Counter(v["label"] for v in res)
        totals.update(c)
        rows.append(f"| {q} | {len(res)} | {c['supported']} | {c['definition']} | {c['partial']} | {c['unsupported']} | {c['meta']} |")
        for v in res:
            if v["label"] == "meta":
                continue
            if v["cites"]:
                cited_total += 1
                cited_ok += v["label"] in ("supported", "definition")
            else:
                uncited_total += 1
                uncited_ok += v["label"] in ("supported", "definition")
            if v["label"] in ("partial", "unsupported"):
                flagged.append(f"- **{v['label']}** ({q}): {v['text']}  \n  _not in the sources:_ {v['unsupported_part']}")
    factual = totals["supported"] + totals["definition"] + totals["partial"] + totals["unsupported"]
    lines += [
        f"{len(answered) - failed} answers judged ({failed} judge failures), {factual} factual claims, {totals['meta']} meta sentences.",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Factual claims supported | {_pct(totals['supported'] + totals['definition'], factual)} |",
        f"| ... of which add an allowed bracketed definition (prompt rule 1a) | {_pct(totals['definition'], factual)} |",
        f"| Partial (adds something not allowed) | {_pct(totals['partial'], factual)} |",
        f"| Unsupported | {_pct(totals['unsupported'], factual)} |",
        f"| Cited claims supported by the chunks they cite | {_pct(cited_ok, cited_total)} |",
        f"| Uncited factual claims supported anyway | {_pct(uncited_ok, uncited_total)} |",
        "",
        *rows,
        "",
        "**Partial and unsupported claims (for the hand check)**",
        "",
        *(flagged or ["None."]),
        "",
    ]
    return lines
