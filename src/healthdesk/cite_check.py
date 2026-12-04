"""Check the model's citations against the sources it was given."""

import re
from dataclasses import dataclass, field

CITE_GROUP = re.compile(r"\[(C\d+(?:\s*,\s*C\d+)*)\]")


@dataclass
class CiteReport:
    text: str  # the answer with invalid citations removed and "[C1, C2]" normalised to "[C1][C2]"
    valid: list[str] = field(default_factory=list)  # ids cited in the text that exist, in first-use order
    invalid: list[str] = field(default_factory=list)  # ids cited that weren't in the sources (removed)
    uncited_sentences: int = 0  # factual-looking sentences with no citation (flagged, not removed)


def _sentences(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        line = line.strip().lstrip("-*0123456789. ").strip()
        if not line or line.startswith("#"):
            continue
        out.extend(s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", line) if s.strip())
    return out


# WHAT: Validates citations in the answer text (not the model's own `cited` list, which can disagree
#       with the text): unknown ids are removed and reported; sentences of 6+ words without a citation
#       are counted.
# WHY:  The model cites chunk ids and code turns them into links (docs/PLAN.md §2), so a made-up id can
#       never become a made-up source. Uncited sentences are only counted in the MVP: the eval reports
#       them and the hand check looks at them.
# WHO CALLS: answer.ask.
def check(text: str, allowed: set[str]) -> CiteReport:
    rep = CiteReport(text="")

    def fix(m: re.Match) -> str:
        ids = [i.strip() for i in m.group(1).split(",")]
        keep = []
        for i in ids:
            if i in allowed:
                keep.append(i)
                if i not in rep.valid:
                    rep.valid.append(i)
            elif i not in rep.invalid:
                rep.invalid.append(i)
        return "".join(f"[{i}]" for i in keep)

    rep.text = re.sub(r"[ \t]+(?=[.,;:])", "", CITE_GROUP.sub(fix, text))
    rep.uncited_sentences = sum(
        1 for s in _sentences(rep.text) if len(s.split()) >= 6 and not CITE_GROUP.search(s)
    )
    return rep
