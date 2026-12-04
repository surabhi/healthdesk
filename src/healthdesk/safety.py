"""Emergency and crisis detection: a fixed safety line that code puts first, whatever retrieval finds.

Added for docs/ADVERSARIAL_REVIEW.md I3: before this, the 911/988 line depended on the question passing
the retrieval floor and on the model following its prompt. "My lips are turning blue..." passed the floor
by 0.007, and a held-out crisis question got 911 only in its second sentence.
"""

import re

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


# WHAT: "crisis", "emergency" or None for a question. Crisis wins if both match.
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
