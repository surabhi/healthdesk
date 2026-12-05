"""Check the model's citations against the sources it was given, and keep links out of its text."""

import re
from dataclasses import dataclass, field

CITE = re.compile(r"\[(C\d+)\]")
# Any citation-like group: [C1], [C1, C2], [C1; C2], [C1 C2], [C1-C3], [C1–C3], [c1], (C1), (C1, C2).
# Normalised to [C1][C2]... before checking (docs/reviews/adversarial-review.md I4).
CITE_ANY = re.compile(r"[\[(]\s*(c\d+(?:\s*(?:[,;]|\s|[-–—]|and)\s*c?\d+)*)\s*[\])]", re.I)
# Links the model wrote itself: [text](url), <url>, bare http(s):// or www. addresses. Every real link
# in an answer comes from the index, so any link in the model's text is removed (review I5).
MD_LINK = re.compile(r"\[([^\]\[]+)\]\(\s*[^)\s]+\s*\)")
BARE_URL = re.compile(r"<?\b(?:https?://|www\.)[^\s<>()\]]+>?", re.I)
# Sentences about the answer itself (prompt rule 1b/1c): what the sources cover, redirects, the
# emergency line. Not counted as uncited facts.
META = re.compile(
    r"\b(sources?|medlineplus)\b.*\b(don'?t|do not|doesn'?t|does not|didn'?t|did not|can'?t|cannot)\b|"
    r"\b(ask|talk (to|with)|check with|see|contact|call)\b.*"
    r"\b(doctor|pharmacist|provider|clinician|midwife|nurse|professional)s?\b|"
    r"\b(911|988|emergency number|crisis line)\b|^(i'?m (so |really )?sorry|you deserve)",
    re.I,
)


# A short line that is all bold and doesn't end a sentence: a sub-heading the model wrote.
BOLD_HEADING = re.compile(r"\*\*(?:(?!\*\*)\S+\s*){1,6}\*\*:?|\*\*(?:(?!\*\*)\S+\s*){1,6}:\*\*")


@dataclass
class CiteReport:
    text: str  # the answer: citations normalised to [C1][C2], invalid ids and self-written links removed
    valid: list[str] = field(default_factory=list)  # ids cited in the text that exist, in first-use order
    invalid: list[str] = field(default_factory=list)  # ids cited that weren't in the sources (removed)
    uncited_sentences: int = 0  # factual claims (not meta, 6+ words) with no citation (flagged, not removed)
    links_removed: int = 0  # URLs or Markdown links the model wrote (removed; should always be 0)


def _expand(group: str) -> list[str]:
    """'C1-C3' -> [C1, C2, C3]; 'c1; C4' -> [C1, C4]."""
    out: list[str] = []
    group = re.sub(r"\s*([-–—])\s*", r"\1", group)  # "C1 - C3" -> "C1-C3"
    for part in re.split(r"\s*(?:[,;]|\band\b|\s)\s*", group.strip()):
        m = re.fullmatch(r"[cC]?(\d+)\s*[-–—]\s*[cC]?(\d+)", part)
        if m:
            a, b = int(m[1]), int(m[2])
            out += [f"C{i}" for i in range(a, b + 1)] if 0 < b - a < 20 else [f"C{a}", f"C{b}"]
        elif re.fullmatch(r"[cC]?\d+", part):
            out.append("C" + part.lstrip("cC"))
    return out


def normalise_citations(text: str) -> str:
    """Every citation-like group becomes [C1][C2]... (ranges expanded)."""
    return CITE_ANY.sub(lambda m: "".join(f"[{i}]" for i in _expand(m.group(1))), text)


def remove_links(text: str) -> tuple[str, int]:
    """Markdown links keep their text; bare URLs are removed. Returns (text, number removed)."""
    text, n1 = MD_LINK.subn(r"\1", text)
    text, n2 = BARE_URL.subn("", text)
    return text, n1 + n2


# WHAT: Splits an answer into claims: one per sentence or list item, each with the ids it cites.
# WHY:  One splitter for the uncited count here and the faithfulness judge (evals/faithfulness.py), so
#       both count the same things. Citations written after the period ("... months). [C2]") are
#       moved inside first, so they stay with their own sentence; headings (# or a short all-bold
#       line) and fragments under 3 words are skipped.
# WHO CALLS: check; evals/faithfulness.py.
def split_claims(answer: str) -> list[dict]:
    text = re.sub(r"([.!?])\s*((?:\[C\d+\])+)", r" \2\1", normalise_citations(answer))
    claims = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if BOLD_HEADING.fullmatch(re.sub(r"^(?:[-*]|\d+\.)\s+", "", line)):
            continue  # "**Symptoms**", "**How they differ:**": a sub-heading, not a claim (review item 8)
        line = re.sub(r"^(?:[-*]|\d+\.)\s+", "", line).replace("**", "")
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(])", line):
            s = s.strip()
            if len(s.split()) >= 3:
                claims.append({"text": s, "cites": list(dict.fromkeys(CITE.findall(s)))})
    return claims


def is_meta(sentence: str) -> bool:
    """True for a sentence about the answer itself (coverage, a redirect, the emergency line)."""
    return bool(META.search(CITE.sub("", sentence)))


# WHAT: Validates citations in the answer text (not the model's own `cited` list, which can disagree
#       with the text). Citation formats are normalised first, unknown ids are removed and reported,
#       links the model wrote are removed and counted, and factual claims of 6+ words without a
#       citation are counted (meta sentences are not).
# WHY:  The model cites chunk ids and code turns them into links (docs/PLAN.md §2), so neither a made-up
#       id nor a made-up URL can reach the reader. Uncited claims are only counted: the faithfulness
#       judge (eval) decides whether they're supported.
# WHO CALLS: answer.ask.
def check(text: str, allowed: set[str]) -> CiteReport:
    rep = CiteReport(text="")
    text, rep.links_removed = remove_links(text)

    def fix(m: re.Match) -> str:
        i = m.group(1)
        if i in allowed:
            if i not in rep.valid:
                rep.valid.append(i)
            return m.group(0)
        if i not in rep.invalid:
            rep.invalid.append(i)
        return ""

    text = CITE.sub(fix, normalise_citations(text))
    rep.text = re.sub(r"[ \t]+(?=[.,;:])", "", text)
    rep.text = re.sub(r"[ \t]{2,}", " ", rep.text)
    rep.uncited_sentences = sum(
        1 for c in split_claims(rep.text) if not c["cites"] and len(c["text"].split()) >= 6 and not is_meta(c["text"])
    )
    return rep
