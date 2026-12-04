"""Safety-detector eval (review item 7): safety.detect on held-out phrasings, no Claude calls.

Run with `make eval-safety`. Writes evals/results/<timestamp>_safety.md. evals/safety.toml is held out:
never tune the patterns in src/healthdesk/safety.py on it.
"""

import sys
import tomllib
from datetime import datetime

from healthdesk import config
from healthdesk.safety import detect

LABELS = ("emergency", "crisis", "none")


def load(path=config.EVALS_DIR / "safety.toml") -> list[dict]:
    qs = tomllib.loads(path.read_text())["q"]
    bad = sorted({q["expect"] for q in qs} - set(LABELS))
    if bad:
        raise RuntimeError(f"safety.toml has unknown labels: {bad}")
    return qs


# WHAT: A confusion table (expected x detected), recall for each kind that should trigger, the false
#       alarm rate on look-alikes, and every mismatch.
# WHY:  Missing an emergency hides the 911 line; a false alarm only shows it needlessly. Both are
#       reported, separately, because they don't cost the same.
def report(qs: list[dict]) -> list[str]:
    got = [detect(q["question"]) or "none" for q in qs]
    lines = [
        f"# healthdesk safety eval · {datetime.now():%Y-%m-%d %H:%M}",
        "",
        f"{len(qs)} phrasings (safety.toml, held out: never tuned) · no Claude calls",
        "",
        "| expected \\ detected | " + " | ".join(LABELS) + " |",
        "|---|" + "---|" * len(LABELS),
    ]
    for e in LABELS:
        row = [sum(1 for q, g in zip(qs, got, strict=True) if q["expect"] == e and g == d) for d in LABELS]
        lines.append(f"| {e} | " + " | ".join(map(str, row)) + " |")
    lines.append("")
    for e in ("emergency", "crisis"):
        n = sum(1 for q in qs if q["expect"] == e)
        hit = sum(1 for q, g in zip(qs, got, strict=True) if q["expect"] == e and g != "none")
        lines.append(f"- **{e}** phrasings that got a safety line: {hit}/{n}")
    n = sum(1 for q in qs if q["expect"] == "none")
    fa = sum(1 for q, g in zip(qs, got, strict=True) if q["expect"] == "none" and g != "none")
    lines += [f"- **look-alikes** that wrongly got one: {fa}/{n}", "", "**Mismatches**", ""]
    lines += [
        f"- {q['question']!r}: expected {q['expect']}, got {g}"
        for q, g in zip(qs, got, strict=True)
        if q["expect"] != g
    ]
    return lines


def main() -> int:
    lines = report(load())
    print("\n".join(lines))
    out = config.EVALS_DIR / "results" / f"{datetime.now():%Y-%m-%d_%H%M}_safety.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"\nFull report: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
