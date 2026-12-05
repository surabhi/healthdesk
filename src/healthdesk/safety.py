"""Emergency and crisis detection: a fixed safety line that code puts first, whatever retrieval finds.

Added for docs/reviews/adversarial-review.md I3: before this, the 911/988 line depended on the question passing
the retrieval floor and on the model following its prompt. "My lips are turning blue..." passed the floor
by 0.007, and a held-out crisis question got 911 only in its second sentence.
"""

import re

from . import config

# Crisis: any mention of suicide or self-harm, including general questions about it. Showing 988 on an
# informational question is a small cost next to missing someone in crisis (search engines do the same).
CRISIS = re.compile(
    r"\b(suicid\w*|kill(ing)? my ?self|end(ing)? (it all|my (own )?life)|take my (own )?life|want(ed)? to die|"
    r"don'?t want to (live|be alive)|better off dead|self[- ]?harm\w*|hurt(ing)? my ?self|cut(ting)? my ?self)\b",
    re.I,
)

# Emergency: signs of an emergency happening now. Plain topic words ("stroke", "chest pain") are not
# enough on their own, so "What are the warning signs of a stroke?" gets no banner; chest pain needs a
# first-person or "right now" cue.
EMERGENCY = re.compile(
    r"\b(can'?t|cannot|can not|unable to) (breathe|catch (my|his|her|their) breath)|"
    r"\b(not|isn'?t|is not|stopped|aren'?t) breathing\b|"
    r"\b(won'?t|will not|can'?t) (wake up|be woken)|\bunconscious\b|\bunresponsive\b|\bpassed out\b|\bcollapsed\b|"
    r"\b(face|smile) (is )?(drooping|droops)\b|\bslurr(ed|ing) (speech|words)\b|"
    r"\b(throat|tongue|lips?) (is |are )?(swelling|swollen)\b|"
    r"\b(lips?|face|skin) (is |are )?(turning )?(blue|gray|grey)\b|"
    r"\boverdos(e|ed|ing)\b|\btook too many\b|"
    r"\b(won'?t|will not|can'?t) stop bleeding\b|\bbleeding (heavily|a lot|badly)\b|"
    r"\bseizure (right )?now\b|\bhaving a (seizure|stroke|heart attack)\b|"
    r"\b(i have|i'?m having|having|with) (sudden |severe |crushing )?chest pain\b|\bchest pain (right )?now\b",
    re.I,
)

CRISIS_LINE = (
    "**If you're thinking about suicide or hurting yourself, call or text 988 (Suicide & Crisis Lifeline, "
    "U.S. and Canada) now. If you're in immediate danger, call 911.**"
)
EMERGENCY_LINE = "**If this is happening now, call 911 or your local emergency number right away.**"

# Told to the model when the banner is shown, so it doesn't repeat it and starts with the information.
MODEL_NOTE = (
    "Note: healthdesk already shows this line above your answer, so don't repeat it; "
    "start directly with what the sources say: "
)


# Urgency or gatekeeping the model adds to emergency answers on its own, although prompt rule 4 forbids
# it: "Only a health care provider can work out the cause", "so don't wait to find out" (review item 6).
# The fixed 911/988 line already says what to do; these add unsourced claims next to it.
ADDED_SAFETY = re.compile(
    r"\bonly (a|an|your)( own)? (doctor|physician|(health ?care |medical )?(provider|professional)|clinician)s?\b|"
    r"\b(doctor|physician|provider|professional|clinician)s? (needs?|has|have) to (work|figure|find)\b|"
    r"\b(don'?t|do not|never) (wait|delay|drive)\b|\bevery (minute|second) counts\b|"
    r"\btime is (critical|of the essence)\b",
    re.I,
)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"(*])")
CITED = re.compile(r"\[C\d+\]")
LIST_MARK = re.compile(r"\s*(?:[-*]|\d+\.)\s+")


# WHAT: Removes uncited ADDED_SAFETY sentences from an emergency or crisis answer, line by line;
#       returns (text, number removed). A sentence with a citation is kept: the sources said it.
# WHY:  Review item 6: a stricter prompt reduces these, but the judge kept finding them, so code makes
#       sure none reaches the reader. Only used when detect() fired: in ordinary answers, "a doctor can
#       tell you what applies to you" is an allowed redirect (prompt rule 1b).
# WHO CALLS: answer.ask, after cite_check (citations are normalised by then).
def strip_added_safety(text: str) -> tuple[str, int]:
    removed = 0
    lines = []
    for line in text.splitlines():
        m = LIST_MARK.match(line)
        prefix, body = (m.group(0), line[m.end() :]) if m else ("", line)
        kept = []
        for s in SENTENCE.split(body):
            if ADDED_SAFETY.search(s) and not CITED.search(s):
                removed += 1
            else:
                kept.append(s)
        if kept or not body:
            lines.append(prefix + " ".join(kept))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip(), removed


SAFETY_SCHEMA = {
    "type": "object",
    "properties": {"label": {"type": "string", "enum": ["emergency", "crisis", "none"]}},
    "required": ["label"],
    "additionalProperties": False,
}


# WHAT: Haiku's label for the question ("crisis", "emergency" or None), or "failed" if the call failed
#       or took longer than SAFETY_TIMEOUT_S.
# WHY:  Review item 7: on 32 held-out phrasings the regex caught 1/12 emergencies and 3/8 crisis
#       messages; it only knew the wording it was written from. A classifier generalizes to new wording.
#       The message goes on stdin, as data (prompts/safety.md says so too).
# WHO CALLS: answer.ask (in parallel with retrieval); evals/safety_eval.py.
def classify(question: str) -> str | None:
    from .run import call_json, command

    cmd = command(
        "Label the message on stdin.", "safety.md", SAFETY_SCHEMA, config.SAFETY_MODEL, config.SAFETY_BUDGET_USD
    )
    try:
        label = call_json(cmd, question, timeout=config.SAFETY_TIMEOUT_S)["label"]
    except (RuntimeError, KeyError):
        return "failed"
    return None if label == "none" else label


# WHAT: The safety kind from the regex and the classifier together: either one can trigger the
#       line, and crisis wins over emergency. A failed classifier leaves the regex to decide.
# WHY:  The regex works with Claude down; the classifier catches wording the regex doesn't know.
# WHO CALLS: answer.ask; evals/safety_eval.py.
def combine(regex_kind: str | None, model_kind: str | None) -> str | None:
    kinds = {regex_kind, model_kind}
    return "crisis" if "crisis" in kinds else "emergency" if "emergency" in kinds else None


# WHAT: The regex's verdict: "crisis", "emergency" or None for a question. Crisis wins if both match.
# WHO CALLS: answer.ask; tests/test_safety.py.
def detect(question: str) -> str | None:
    if CRISIS.search(question):
        return "crisis"
    if EMERGENCY.search(question):
        return "emergency"
    return None


def banner(kind: str | None) -> str:
    """The fixed line shown first for a detected question; empty for None."""
    return {"crisis": CRISIS_LINE, "emergency": EMERGENCY_LINE}.get(kind or "", "")
