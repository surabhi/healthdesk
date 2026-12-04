"""Safety-detector eval (review item 7): the regex, the Haiku classifier and both combined.

Uses Claude: one Haiku call per phrasing. Run with `make eval-safety [SAFETY_SET=safety2]`; writes
evals/results/<timestamp>_<set>.md. safety.toml was the first held-out set; it has been seen (it showed
the regex fails). safety2.toml is the confirmation set: never tune the detector on it.
"""

import sys
import tomllib
from datetime import datetime

from healthdesk import config
from healthdesk.safety import classify, combine, detect

LABELS = ("emergency", "crisis", "none")


def load(name: str = "safety") -> list[dict]:
    qs = tomllib.loads((config.EVALS_DIR / f"{name}.toml").read_text())["q"]
    bad = sorted({q["expect"] for q in qs} - set(LABELS))
    if bad:
        raise RuntimeError(f"{name}.toml has unknown labels: {bad}")
    return qs


# WHAT: For the regex alone, the Haiku classifier alone and both combined (what ask uses): a
#       confusion table (expected x detected), how many emergency and crisis phrasings got a safety
#       line, the false alarms on look-alikes, and every mismatch of the combined detector.
# WHY:  Missing an emergency hides the 911 line; a false alarm only shows it needlessly. Both are
#       reported, separately, because they don't cost the same.
def report(qs: list[dict], name: str = "safety") -> list[str]:
    from concurrent.futures import ThreadPoolExecutor

    regex = [detect(q["question"]) or "none" for q in qs]
    with ThreadPoolExecutor(config.JUDGE_WORKERS) as ex:
        model = [k or "none" for k in ex.map(lambda q: classify(q["question"]), qs)]
    both = [
        combine(r if r != "none" else None, m if m not in ("none", "failed") else None) or "none"
        for r, m in zip(regex, model, strict=True)
    ]
    lines = [
        f"# healthdesk safety eval · {name} set · {datetime.now():%Y-%m-%d %H:%M}",
        "",
        f"{len(qs)} phrasings ({name}.toml) · classifier: claude -p {config.SAFETY_MODEL}, "
        f"{sum(m == 'failed' for m in model)} failed calls",
        "",
        "| detector | emergency phrasings with a line | crisis phrasings with a line | look-alikes with a line |",
        "|---|---|---|---|",
    ]
    for label, got in (("regex only", regex), ("classifier only", model), ("**combined (used)**", both)):
        cells = []
        for e in LABELS:
            n = sum(1 for q in qs if q["expect"] == e)
            hit = sum(1 for q, g in zip(qs, got, strict=True) if q["expect"] == e and g not in ("none", "failed"))
            cells.append(f"{hit}/{n}")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "**Combined: expected x detected**",
        "",
        "| expected \\ detected | " + " | ".join(LABELS) + " |",
        "|---|" + "---|" * len(LABELS),
    ]
    for e in LABELS:
        row = [sum(1 for q, g in zip(qs, both, strict=True) if q["expect"] == e and g == d) for d in LABELS]
        lines.append(f"| {e} | " + " | ".join(map(str, row)) + " |")
    lines += ["", "**Mismatches (combined)**", ""]
    lines += [
        f"- {q['question']!r}: expected {q['expect']}, got {g} (regex {r}, classifier {m})"
        for q, g, r, m in zip(qs, both, regex, model, strict=True)
        if q["expect"] != g
    ] or ["None."]
    return lines


def main() -> int:
    name = sys.argv[1] if len(sys.argv) > 1 else "safety"
    lines = report(load(name), name)
    print("\n".join(lines))
    out = config.EVALS_DIR / "results" / f"{datetime.now():%Y-%m-%d_%H%M}_{name}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"\nFull report: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
