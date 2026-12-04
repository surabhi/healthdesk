# healthdesk

Ask a plain-language health question and get a short answer grounded in **MedlinePlus** (U.S. National Library of Medicine), with a citation on the facts and links to the source pages.

```
$ healthdesk ask "What is preeclampsia?"
## What is preeclampsia?

Preeclampsia is a serious type of high blood pressure that can happen during pregnancy ... [C2]
...
**Sources**
- [C1][C2] High Blood Pressure in Pregnancy · https://medlineplus.gov/highbloodpressureinpregnancy.html
...
_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04). General information, not medical advice._
```

It's a small **retrieval-augmented generation (RAG)** project: hybrid search over ~1,000 MedlinePlus health topics, then one Claude call that may only use what the search found.

## How it works

```
refresh:  MedlinePlus XML (free, no key) → parse (English, public-domain fields only) → chunk by section
          → SQLite FTS5 index (BM25) + bge-small embeddings (local, CPU) 

ask:      question → BM25 top 50 + embedding top 50 → reciprocal rank fusion → top 10 chunks (≤3 per topic)
          → retrieval floor (skip Claude if nothing relevant) → claude -p (Sonnet, no tools, JSON schema)
          → citation check (code) → Markdown with sources, links and related topics from the index
```

- **The model can't invent sources.** It cites chunk ids like `[C3]`; code checks them and turns them into MedlinePlus URLs. Read-more links and related topics come from the index too.
- **Most off-topic questions never reach Claude.** If the best embedding match is weak, healthdesk says MedlinePlus doesn't cover it without calling Claude. Naming a topic (its title, a multi-word name like "change of life" or an acronym like "PCOS") rescues a question just below the cutoff. Single-word aliases don't count, because many are everyday words or slang ("crypto", "period", "grass"). Off-topic questions that still score high ("How do I grow grass in shade?") are refused by the model.
- **No personal medical advice.** The prompt redirects dose/diagnosis questions to a clinician and tells people with emergency symptoms to call 911.
- **Claude runs on your subscription** through `claude -p` (`ANTHROPIC_API_KEY` is removed from the environment), with no tools, no MCP servers and none of your own Claude Code settings.

## Setup

Needs Python 3.12 and the `claude` CLI, logged in.

```bash
cd healthdesk
python3.12 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/healthdesk refresh      # ~6 min on an older Intel Mac (embedding is most of it); downloads ~5 MB data + ~65 MB model once
```

## Use

```bash
.venv/bin/healthdesk ask "What are the symptoms of menopause?"     # answer, also saved to output/
.venv/bin/healthdesk search "change of life" -v                    # ranked chunks, no Claude call
.venv/bin/healthdesk eval                                          # retrieval metrics (no Claude)
.venv/bin/healthdesk eval --answers                                # + one Sonnet answer per gold question (~2.5 min)
.venv/bin/pytest                                                   # unit tests (no network, no Claude)
```

Run `refresh` now and then: MedlinePlus publishes new files Tuesday–Saturday, and answers warn when the index is more than 30 days old.

## Evaluation (2026-12-04)

41 hand-written questions in `evals/gold.toml`: 19 normal (9 women's health), 5 everyday-wording, 3 multi-topic, 12 off-topic (8 of them contain a topic alias such as "crypto" or "labor"), 1 personal-advice, 1 emergency.

| Retrieval mode | hit@10 | MRR | off-topic refused before Claude |
|---|---|---|---|
| **hybrid (used)** | **29/29** | 0.89 | 10/12 |
| BM25 only | 26/29 | 0.85 | n/a |
| embeddings only | 29/29 | 0.89 | 10/12 |

Answers: 40/41 pass the code checks. The code checks the model's answer text, not the footer (which always mentions a clinician):
- in-scope: answered, with valid citations (0 invalid citation ids)
- off-topic: refused
- advice: redirects to a clinician and gives no dose
- emergency: the first sentence says to call 911

The one fail is "How do I protect my privacy on Facebook?": it passes the retrieval floor on cosine alone, and Claude answers the small part the health sources cover instead of refusing. A claim-by-claim hand check of 4 answers found every claim supported by its cited source.

Caveats: the settings (candidate pool, per-topic cap, top-k, cutoff) were tuned on this same gold set, so these numbers are optimistic. On this set hybrid ties embeddings-only; BM25 isn't adding measurable recall yet. Claude often cites a group of 2–3 sentences rather than every sentence (the eval counts ~5 uncited sentences per answer).

## Data and licensing

Only the public-domain parts of the MedlinePlus Health Topics XML are indexed (titles, summaries, also-called names, groups, related topics). Copyrighted content licensed to NLM (A.D.A.M. encyclopedia, drug and herb monographs, images) is never fetched or indexed; external sites appear only as links. Source: MedlinePlus, National Library of Medicine.

MedlinePlus is U.S.-focused (for example "call 911"), and this is general information, not medical advice.

## Layout

```
src/healthdesk/   download, parse, chunk, index, retrieve, answer, cite_check, run (claude -p), main (CLI)
prompts/          answerer.md (the system prompt)
evals/            gold.toml, run_eval.py, results/ (gitignored)
tests/            unit tests + a 15-topic real-data fixture
data/, output/    gitignored: index, model cache, raw downloads, saved answers
docs/PLAN.md      the plan and decisions
```
