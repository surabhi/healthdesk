# Architecture and design decisions

> Moved from the top-level README to keep it short. The flow diagram is in the [README](../README.md#how-it-works); the full plan and decisions log are in [PLAN.md](PLAN.md).

## How it works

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
- **Hybrid retrieval, fused by rank.** BM25 catches rare terms and acronyms ("eGFR", the exact words of stroke symptoms); embeddings catch everyday wording ("leak a little pee when I sneeze"). Reciprocal rank fusion combines them without calibrating two kinds of score. On about 30 questions per set the gain is a direction, not a proven win ([Retrieval](EVALUATION.md#retrieval)).
- **Refuse before the model when possible.** A cosine floor is the cheapest and most predictable refusal: off-topic questions scored 0.50–0.54 and in-scope ones 0.67–0.92 on the dev set. The model is the second line, for off-topic questions that still score high.
- **The model cites ids, never URLs.** It sees chunks labelled `[C1]`…`[C10]`; code checks every id and renders the links, so a made-up source or link can't reach the reader.
- **Safety in code, not in the prompt.** A prompt rule is a request. The 911/988 line is fixed text that code puts first, so it survives a retrieval miss and a Claude outage.
- **`claude -p` instead of the API.** It runs on a Claude subscription with no API key, with tools, MCP servers, hooks and user settings turned off. The cost: the CLI isn't fully hermetic (see [How it works](#how-it-works) above); that's documented and mitigated rather than hidden.
- **No agents.** One retrieval and one model call. There is nothing for an agent loop to decide, and it would add cost and run-to-run variation.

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

In the realistic mix ([Evaluation](EVALUATION.md#answers)), 6 of 20 questions got a full answer, 12 a partial one, and 2 were refused.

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
