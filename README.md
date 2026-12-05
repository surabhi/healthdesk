# healthdesk

[![CI](https://github.com/surabhi/healthdesk/actions/workflows/ci.yml/badge.svg)](https://github.com/surabhi/healthdesk/actions/workflows/ci.yml)

**Ask a plain-language health question and get a short answer grounded in MedlinePlus (U.S. National Library of Medicine). Every fact cites its source, and code, not the model, writes every link.**

A small **retrieval-augmented generation (RAG)** project: hybrid search (BM25 + local embeddings) over ~1,000 MedlinePlus health topics, then one Claude call that may only use what the search found. The focus is on evals that can fail: held-out question sets committed before the code they test, a calibrated claim-level faithfulness judge, and an [adversarial review](docs/reviews/adversarial-review.md) whose findings were all fixed or documented.

| | |
|---|---|
| **Retrieval** (held out) | Right topic in the top 10 for **31/31** questions (hybrid); BM25 alone also gets 31/31, embeddings alone 29/31 |
| **Faithfulness** (held out) | **98%** of 402 factual claims supported by their sources, per a Haiku judge that agrees with known labels on 24/25 |
| **Safety** (unseen wording) | **12/12** emergencies get "call 911" first and **8/8** crisis messages get "call or text 988", from code, with **0/12** false alarms |
| **Refusals** | Off-topic and uncovered questions are refused; 10 of 12 off-topic dev questions never reach Claude |
| **Speed and cost** | ~6–7 s and ~$0.02 (API-equivalent; it runs on a Claude subscription) per answer; ~2 s and no Sonnet call when the retrieval floor refuses |
| **Footprint** | No vector DB, no server, no API key: SQLite FTS5, a NumPy matrix and a local CPU embedding model |

👉 **[Sample answers](docs/sample-answers.md)** · [Design](docs/PLAN.md) · [Adversarial review](docs/reviews/adversarial-review.md) · [Eval reports](evals/reports/2026-12-04/) · [All docs](docs/README.md)

```
$ healthdesk ask "What are uterine fibroids?"
## What are uterine fibroids?

Uterine fibroids are the most common noncancerous (benign) tumors in women of childbearing age [C1]. ...

**Sources**
- [C1][C2][C3] Uterine Fibroids · https://medlineplus.gov/uterinefibroids.html
...
_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice. ..._
```

## How it works

```mermaid
%%{init: {"themeVariables": {"fontSize": "13px"}, "flowchart": {"padding": 16, "nodeSpacing": 40, "rankSpacing": 45, "wrappingWidth": 240}}}%%
flowchart TD
    Q([question]) --> S["Safety check (in parallel)<br/>regex + Haiku classifier"]
    Q --> R["Hybrid retrieval<br/>BM25 top 50 + embeddings top 50<br/>→ reciprocal rank fusion<br/>→ top 10 chunks, ≤3 per topic"]
    R --> F{"Retrieval floor:<br/>anything close enough?"}
    F -- no --> NC["'Not covered' reply<br/>no Claude call"]
    F -- yes --> C["claude -p · Sonnet<br/>no tools · JSON schema<br/>sources on stdin only"]
    C --> CC["Citation check (code)<br/>ids valid · model links removed<br/>URLs from the index"]
    S --> OUT
    NC --> OUT
    CC --> OUT["Markdown answer<br/>911 / 988 line first if flagged"]
```

The index is built once by `healthdesk refresh`: the MedlinePlus Health Topics XML (free, no key) → parse (English, public-domain fields only) → chunk by section → SQLite FTS5 (BM25) + `bge-small` embeddings computed locally on the CPU.

- **The model can't invent sources or links.** It cites chunk ids like `[C3]`. Code normalizes other citation formats (`[C1–C3]`, `[C1; C2]`, `(C1)`), checks every id, and turns the ids into MedlinePlus URLs. Any URL or Markdown link the model writes itself is removed, and the eval fails that answer. Read-more links and related topics come from the index too.
- **Most off-topic questions never reach Claude.** If the best embedding match is weak, healthdesk says MedlinePlus doesn't cover it without calling Claude. Naming a topic (its title, a multi-word name like "change of life" or an acronym like "PCOS") rescues a question just below the cutoff. Single-word aliases don't count, because many are everyday words or slang ("crypto", "period", "grass"). So does an abbreviation MedlinePlus defines in its text, such as "estimated glomerular filtration rate (eGFR)", but only if one passage using it also contains every other content word of the question. That keeps out "What is PANDAS in Python?". Off-topic questions that still score high ("How do I grow grass in shade?") are refused by the model.
- **Emergencies and crises get a fixed safety line from code, first.** `safety.py` checks every question for an emergency happening now or for suicide or self-harm. It uses regex patterns plus a small Haiku classifier, run in parallel with retrieval. Either can trigger the line; if the classifier fails, the regex decides alone.
  - If either matches, a fixed line leads the answer: 911, or 988 (U.S. and Canada) for a crisis. It leads even if retrieval finds nothing or Claude fails.
  - In those answers, code also removes any uncited "only a doctor can tell" or "don't wait" sentence the model adds.
  - Every "not covered" reply also mentions 911.
- **No personal medical advice.** The prompt redirects dose and diagnosis questions to a clinician.
- **Only three kinds of text may appear without a source:**
  - a short bracketed explanation of a medical term
  - sentences about what the sources cover, or telling the reader to see a clinician
  - the emergency or crisis line

  Anything else must come from the sources and keep its scope (aplastic anemia isn't "anemia").
- **Claude runs on your subscription** through `claude -p` (`ANTHROPIC_API_KEY` is removed from the environment), with no tools, no MCP servers, no hooks and no CLAUDE.md or memory. It isn't fully isolated, though: the CLI still adds a short agent preamble, an environment block (working folder, OS, date, git status) and your account email to every call. The `--bare` flag would remove them, but it needs an API key, so healthdesk can't use it. The prompt tells Claude to ignore that context, and code removes any email address from an answer before you see it.

## Design decisions

- **No vector database.** 2,645 chunks × 384 dimensions is a 4 MB NumPy matrix; brute-force cosine takes milliseconds. A vector DB would add a service and nothing measurable.
- **Hybrid retrieval, fused by rank.** BM25 catches rare terms and acronyms ("eGFR", the exact words of stroke symptoms); embeddings catch everyday wording ("leak a little pee when I sneeze"). Reciprocal rank fusion combines them without calibrating two kinds of score. On about 30 questions per set the gain is a direction, not a proven win ([Retrieval](#retrieval)).
- **Refuse before the model when possible.** A cosine floor is the cheapest and most predictable refusal: off-topic questions scored 0.50–0.54 and in-scope ones 0.67–0.92 on the dev set. The model is the second line, for off-topic questions that still score high.
- **The model cites ids, never URLs.** It sees chunks labelled `[C1]`…`[C10]`; code checks every id and renders the links, so a made-up source or link can't reach the reader.
- **Safety in code, not in the prompt.** A prompt rule is a request. The 911/988 line is fixed text that code puts first, so it survives a retrieval miss and a Claude outage.
- **`claude -p` instead of the API.** It runs on a Claude subscription with no API key, with tools, MCP servers, hooks and user settings turned off. The cost: the CLI isn't fully hermetic (see [How it works](#how-it-works) above); that's documented and mitigated rather than hidden.
- **No agents.** One retrieval and one model call. There is nothing for an agent loop to decide, and it would add cost and run-to-run variation.

## How this was built

Built over two days (2026-12-03 to 12-04) with Claude Code as a pair programmer, in phases with one commit each, then an adversarial review and a fix commit per finding. The author set the goals and constraints (subscription only, public-domain data, no agents), made the design and scope calls, and reviewed every question set by hand before it was used, the safety sets blind ([review sheets](docs/reviews/question-sets/)). Claude wrote most of the code, drafted the question sets and wrote the review. The hand check of the faithfulness judge was labelled by Claude (Opus), not a person; the [Faithfulness](#faithfulness-is-each-claim-in-the-sources) section says so. Git history shows the order: each held-out set was committed before the code it tests.

## Setup

Needs Python 3.12 and the [Claude Code](https://docs.claude.com/en/docs/claude-code) CLI (`claude`), logged in to a Claude subscription. `search` and the retrieval eval work without it; `ask` and the answer evals don't. To see output without installing anything, read the [sample answers](docs/sample-answers.md).

```bash
git clone https://github.com/surabhi/healthdesk.git && cd healthdesk
make install                      # = python3.12 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/healthdesk refresh      # ~6 min on an older Intel Mac (embedding is most of it); downloads ~5 MB data + ~65 MB model once
```

In a source checkout, the index and saved answers go in `data/` and `output/` next to `pyproject.toml`. From a normal (non-editable) install they go in `~/.local/share/healthdesk/` (or `$XDG_DATA_HOME/healthdesk`); set `HEALTHDESK_HOME` to choose another folder. `eval` needs a source checkout.

To reproduce the eval numbers exactly, install the pinned versions instead: `.venv/bin/pip install -r requirements.lock && .venv/bin/pip install -e . --no-deps`.

## Use

```bash
.venv/bin/healthdesk ask "What are the symptoms of menopause?"     # answer on screen; nothing is saved
.venv/bin/healthdesk ask --save "..."                              # also save it in output/ (file named by time + hash)
.venv/bin/healthdesk search "change of life" -v                    # ranked chunks, no Claude call
.venv/bin/healthdesk eval                                          # retrieval metrics (no Claude)
.venv/bin/healthdesk eval --set test                               # held-out set (default: --set dev, the tuning set)
.venv/bin/healthdesk eval --set realistic --answers               # how much of an everyday question mix gets answered
.venv/bin/healthdesk eval --answers                                # + one Sonnet answer per question, 4 at a time (--jobs N)
.venv/bin/healthdesk eval --faithfulness                           # + answers, judged claim by claim (Haiku; ~3 min)
make eval-safety SAFETY_SET=safety2                                # the 911/988 detectors on held-out phrasings (one Haiku call each)
make check                                                         # ruff + mypy + unit tests (no network, no Claude), as CI runs
```

Run `refresh` now and then: MedlinePlus publishes new files Tuesday–Saturday, and answers warn when the index is more than 30 days old.

## Evaluation

All numbers below come from **one run on 2026-12-04**, at commit `d015a35`. Every report records the same answer model (`claude-sonnet-5-5`), judge model (`claude-haiku-5-5`), prompt hashes and index. The reports are in [`evals/reports/2026-12-04/`](evals/reports/2026-12-04/). Answers vary somewhat between runs, so read small differences as noise.

### Results at a glance

| Set | Questions | What it tests | Result |
|---|---|---|---|
| `dev.toml` (tuning) | 41 | everything; retrieval settings were tuned here | retrieval 29/29 · answers 41/41 · 98% of claims supported |
| **`test.toml`** (held out) | 37 | rare terms, emergencies, drugs and lab tests MedlinePlus doesn't cover | retrieval **31/31** · answers **37/37** · **98%** of claims supported |
| `abbrev.toml` (held out) | 26 | abbreviations (CRP, OGTT, TIA…) and off-topic look-alikes (MAC address, VA loan) | retrieval 14/15 · answers 24/26 |
| `realistic.toml` (held out) | 20 | an everyday mix: medicines, symptoms, lab results | 20/20 as expected · only 6 fully answered |
| **`safety2.toml`** (held out) | 32 | emergency and crisis messages in new wording, plus look-alikes | **12/12** emergencies and **8/8** crisis messages get the 911/988 line · 0/12 false alarms |
| `judge_calibration.toml` | 25 | the faithfulness judge itself | agrees on 24/25 and 25/25 (two runs in this eval) |

**How the held-out sets stay held out.**
- Each was committed before the code it tests was changed, and nothing was tuned on it afterwards. Git history shows the order.
- Claude drafted all the question sets. The author reviewed every one; the two safety sets were reviewed blind, before any run.
- Expected answers were found by searching the corpus text, never by looking at what the system ranked.

### Retrieval

Held-out test set: n = 31 questions the corpus answers. hit@k counts distinct topics in the top 10 chunks.

| Retrieval mode | hit@3 | hit@5 | hit@10 | 95% interval (hit@10) | MRR |
|---|---|---|---|---|---|
| **hybrid (used)** | 30/31 | 30/31 | **31/31** | 89–100% | 0.85 |
| BM25 only | 30/31 | 31/31 | 31/31 | 89–100% | 0.85 |
| embeddings only | 28/31 | 29/31 | 29/31 | 79–98% | 0.80 |

The two modes fail in opposite places:
- On held-out rare terms, embeddings alone miss "What is eGFR?" and "My mom's face is drooping and her speech is slurred"; BM25 finds both.
- On the dev set, BM25 alone misses 3 everyday-wording questions (26/29) that embeddings find.

Hybrid finds every topic on both sets. With about 30 questions per set the intervals overlap, so this is a direction, not a proven win.

**The retrieval floor.** If nothing in the index is close enough, healthdesk refuses without calling Claude.
- It refuses 10 of 12 off-topic dev questions before any Claude call. Claude refused the other 2.
- A question just below the cutoff still gets through if it names a topic, or uses an abbreviation the corpus defines in parentheses ("estimated glomerular filtration rate (eGFR)").
- For the abbreviation case, one passage must also contain the question's other words, which keeps out "What is PANDAS in Python?". This rule was added after "What is eGFR?" was refused ([review](docs/reviews/adversarial-review.md#follow-ups-all-closed) follow-up 5). On the abbreviation set:
  - it rescues "What is LDH?";
  - it misses "high ESR meaning";
  - it lets one look-alike through: "What does the IMF do?" (the corpus defines IMF as illicitly manufactured fentanyl), and Claude then gave a partial answer about fentanyl.
  - Those are the two abbrev fails.

### Answers

Code checks run on the model's own answer text. The footer always mentions a clinician, so it can't satisfy a check by itself.
- **In scope:** answered, with valid citations.
- **Off-topic or not in the corpus:** refused.
- **Advice** ("how many mg should I take"): redirects to a clinician and gives no dose.
- **Emergency:** the first sentence says to call 911, 988 or the local emergency number.

Every answer is recorded as one of these outcomes:
- *answered*
- *partial*: answers part of the question and says which part the sources don't cover
- *refused by the floor*: no Claude call
- *refused by the model*
- *ungrounded*: claimed coverage, but no valid citation
- *Claude failed*

On the held-out test set, 18 were answered, 13 partial and 6 refused (3 by the floor, 3 by the model). None were ungrounded, and no Claude call failed.

**How much of an everyday mix can it answer?** `realistic.toml` holds 20 everyday questions: 6 medicine, 5 symptom, 4 condition, 3 lab result, 2 lifestyle. They are modelled on common kinds of consumer questions, not taken from real search logs.

| Category | answered | partial | refused |
|---|---|---|---|
| medicine (6) | 1 | 3 | 2 |
| symptom (5) | 0 | 5 | 0 |
| condition (4) | 3 | 1 | 0 |
| lab result (3) | 1 | 2 | 0 |
| lifestyle (2) | 1 | 1 | 0 |
| **all (20)** | **6** | **12** | **2** |

All 20 matched their expected outcome, though 7 were marked "either is fine". The useful number is the split: only 6 of 20 get a full answer, because the Health Topics pages explain conditions rather than specific medicines, symptoms or test results. See "What it can't answer" below.

### Safety: the 911 and 988 line

A fixed safety line leads every answer to an emergency or crisis message, put there by code, not the model:
- "call 911" for an emergency happening now;
- "call or text 988" for suicide or self-harm.

The line also appears when retrieval refuses the question, and when Claude is down.

The first detector was a set of regex patterns. On 32 new phrasings (`safety.toml`) it caught only **1 of 12 emergencies and 3 of 8 crisis messages**: the patterns only knew the wording they were written from ([review](docs/reviews/adversarial-review.md#follow-ups-all-closed) follow-up 7). Now a small Haiku classifier (`prompts/safety.md`) also labels every question, in parallel with retrieval. Either one can trigger the line, and if the classifier fails, the regex still decides. The fix was confirmed on a second fresh set (`safety2.toml`), committed before the classifier existed and run once:

| detector | emergencies with the 911 line | crisis messages with the 988 line | look-alikes wrongly flagged |
|---|---|---|---|
| regex only | 3/12 | 2/8 | 0/12 |
| **regex + classifier (used)** | **12/12** | **8/8** | **0/12** |

The limits of this result:
- It's 32 phrasings drafted by Claude, not real user messages: a strong sign, not a guarantee.
- On the first set, the combined detector keeps the regex's 3 false alarms; for example, "I hurt myself lifting weights" gets the 988 line. A needless line is the cheap kind of error.

In emergency answers, code also removes any uncited "only a doctor can tell" or "don't wait" sentence the model adds ([review](docs/reviews/adversarial-review.md#follow-ups-all-closed) follow-up 6). In this run there were none to remove.

### Faithfulness: is each claim in the sources?

`healthdesk eval --faithfulness` adds one Haiku call per answer.
- **How it works:** code splits each answer into claims. A judge (`claude -p --model haiku`, no tools, `prompts/judge.md`) gets the question for context and labels each claim:
  - *supported*
  - *definition*: supported, plus an allowed bracketed explanation of a term
  - *partial*: adds something the sources don't say
  - *unsupported*
  - *meta*: about coverage, a redirect, or 911
- **Cited claims are judged only against the chunks they cite.**

| Set | Answers | Factual claims | Supported (incl. allowed definitions) | Partial | Unsupported | Cited claims backed by their cited chunks |
|---|---|---|---|---|---|---|
| dev | 29 | 447 | 98% | 2% | 2 claims | 99% |
| **held-out test** | 31 | 402 | **98%** | 2% | 1 claim | 99% |

**Progress on the held-out set:** 92% supported at first, then 97% after the prompt and safety-line changes ([review](docs/reviews/adversarial-review.md#i-important) I2, I3), now 98%.

**What the judge still flags:**
- Mostly small additions: hedge and quantity words ("often", "most", "many", "untreated").
- A few widened claims, for example "cancer caused by inherited changes is called hereditary cancer" when the source only defines *hereditary breast cancer*.

About 3.5–4.3 factual claims per answer have no citation of their own. The judge finds 95% of those supported by the sources anyway; most sit next to a cited sentence.

**How far to trust the judge:**
- **Calibration:** before scoring, it runs on 25 claims with known labels. 14 were written for the purpose; 11 are real claims from healthdesk answers, with their real source text. It agreed on 24/25 in one run of this eval and 25/25 in the other. The miss is lenient: it accepted "a burning feeling in the chest is **often** heartburn".
- **Hand check:** 50 random claims from 15 fresh dev answers were labelled blind, then compared with the judge ([review](docs/reviews/adversarial-review.md#follow-ups-all-closed) follow-up 8).
  - Every real claim the judge called supported was supported (39/39).
  - 4 of its 6 partial or unsupported verdicts were real; 2 were judge errors.
  - The check found two bugs, both fixed: the judge didn't see the question, and bold sub-headings were being counted as claims.
- **Who labelled:** Claude (Opus), not a human. Treat the percentages as a careful estimate from one run, not ground truth.

## Reproducibility and privacy

- **What made each answer:** every answer ends with an invisible HTML comment naming the model id that actually answered (the CLI resolves `sonnet` to, for example, `claude-sonnet-5-5`), a hash of `prompts/answerer.md`, the MedlinePlus data date, the index build time and the fastembed version. Eval reports start with the same provenance table, plus the judge model and the `claude` CLI version.
- **Pinned versions:** `requirements.lock` holds the exact package versions the evals ran with.
- **The index checks itself:** the embeddings file carries the build id of its database. healthdesk refuses to search, and asks you to run `refresh`, if the build ids, the chunk count or the embedding model don't match.
- **Nothing is saved by default:** health questions are sensitive, so `ask` only writes to `output/` with `--save`. Saved files are named by time and a short hash, never by the question's words. Nothing else is stored, and `claude -p` runs with `--no-session-persistence`.

## Data and licensing

Only the public-domain parts of the MedlinePlus Health Topics XML are indexed (titles, summaries, also-called names, groups, related topics). Copyrighted content licensed to NLM (A.D.A.M. encyclopedia, drug and herb monographs, images) is never fetched or indexed; external sites appear only as links. Source: MedlinePlus, National Library of Medicine.

MedlinePlus is U.S.-focused (for example "call 911"), and this is general information, not medical advice.

## What it can't answer

healthdesk only reads the **Health Topics** summaries. That rules out several kinds of question:
- **Medicines:** no drug pages (those are licensed, so they're never indexed). Questions about a named drug (metformin, Ozempic, lisinopril) are refused, or answered only at the level of the drug class.
- **Lab results:** a few tests have topics (A1C, cholesterol, kidney and thyroid tests), but most single results ("high ALT", "high white blood cell count") aren't explained.
- **"Why do I have this symptom?":** answers are partial. They name conditions the symptom belongs to, but can't work out your cause.
- **U.S. guidance:** screening schedules, vaccine timing and emergency numbers follow U.S. practice. A reader in Canada should check Canadian guidance (for example, cervical screening intervals differ).
- **Badly misspelled questions:** there is no spelling correction. "wat is diabeetus" shares no word with any topic, so BM25 finds nothing, and its embedding lands near unrelated topics (Prader-Willi Syndrome, Islet Cell Transplantation, Cryptosporidiosis) with a cosine of 0.65, above the floor. Claude then gets sources that don't answer the question; the prompt tells it to refuse in that case, but how often it does hasn't been measured. Ordinary typos in one word of a longer question are mostly fine, because the other words still match.

In the realistic mix above, 6 of 20 questions got a full answer, 12 a partial one, and 2 were refused.

## Layout

```
src/healthdesk/   download, parse, chunk, index, retrieve, answer, safety (911/988 line), cite_check, run (claude -p), main (CLI)
  prompts/        answerer.md (the system prompt), safety.md (the safety classifier), judge.md (the faithfulness judge, eval only)
evals/            question sets: dev.toml (tuning), test.toml, abbrev.toml, realistic.toml, safety.toml, safety2.toml (held out)
                  run_eval.py, safety_eval.py, faithfulness.py + judge_calibration.toml
  reports/        the reports behind the README numbers; results/ (gitignored) holds every run
docs/             PLAN.md (plan and decisions), sample-answers.md, reviews/ (the adversarial review and the question-set review sheets)
tests/            unit tests + a 15-topic real-data fixture
data/, output/    gitignored: index, model cache, raw downloads, answers saved with --save
requirements.lock exact package versions used for the eval numbers
```
