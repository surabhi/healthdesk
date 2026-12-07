# healthdesk: Cited Health Q&A over MedlinePlus (RAG) · Planning Doc

_Created 2026-12-03 · v1.1 (2026-12-04): renamed to healthdesk; standalone project; MVP scope only; English only · Status: **MVP built 2026-12-04** (see §16 for results and what changed while building) · Uses the same `claude -p` pattern as the author's other projects but shares no code with them · **Audience: adults**_

> **Reading this doc:** this is the original plan, kept and updated while building. Sections 0–12 describe what was planned; §16 records what changed during the build and the review that followed. Intermediate numbers in §16 are superseded: the current design and layout are in [ARCHITECTURE.md](ARCHITECTURE.md), the results in [EVALUATION.md](EVALUATION.md), and the review is in [reviews/adversarial-review.md](reviews/adversarial-review.md).

## 0. MVP scope

This plan is the **MVP only**. The project is **standalone**: it does not depend on or connect to any other project here.

| MVP (build this) | Not in the MVP (ideas only, not planned) |
|---|---|
| Download + parse the MedlinePlus Health Topics XML (English), section-aware chunking, SQLite FTS5 (BM25) + local embeddings, hybrid retrieval with reciprocal rank fusion | Query rewriting, LLM reranking |
| `healthdesk ask "..."`: one `claude -p` call (Sonnet) that answers **only** from the retrieved chunks, with citations, and says "not covered" when it should | LLM-judge faithfulness scoring (added after the build: review I1, §16) |
| Citation checker (code) + "not covered" path | Model comparisons beyond the embedding ablation |
| ~30-question gold set: retrieval hit@k and refusal checks | — |

Done for the MVP means: `healthdesk refresh` builds the index from today's XML, and `healthdesk ask "what is preeclampsia?"` gives a correct, cited Markdown answer. A question the data doesn't cover gives a polite "not covered".


## 1. Goal

A small **retrieval-augmented generation (RAG)** tool that answers plain-language health background questions ("What is PCOS?", "What does A1C measure?", "What's the difference between type 1 and type 2 diabetes?"). Every claim must be **grounded in and cited to MedlinePlus**, the U.S. National Library of Medicine's consumer health site.

Why build it:
- It covers women's health topics well (pregnancy, menopause, PCOS, breast and gynecologic cancers, heart disease in women); the gold set (§10) includes them.
- It teaches the core RAG skills the multi-agent projects don't: **ingestion, chunking, hybrid retrieval, grounded generation, citation checks, and retrieval evals**.

**Not goals:** chat mode or follow-up questions (each `ask` is one question, one answer); Spanish; integration with other projects; medical advice, symptom checking or diagnosis. Every answer ends with a short "not medical advice; talk to a clinician" line (§7).

### Decisions log

| Decision | Choice | Why |
|---|---|---|
| LLM access | `claude -p` only (subscription login), `ANTHROPIC_API_KEY` removed from env | Same rule as the author's other projects; no API billing |
| Data | MedlinePlus Health Topics XML, **English only** (no Spanish) | Free, no key, public domain summaries, updated Tue–Sat |
| What gets indexed | **Only public-domain fields** (§5.2) | Licensed content (A.D.A.M., drug monographs) can't be redistributed |
| Search | SQLite FTS5 (built into Python) + `fastembed` local embeddings, fused with RRF | No server, no brew installs, no paid embeddings API |
| Vector store | A NumPy `.npy` matrix + brute-force cosine | About 1,000 topics → a few thousand chunks; a vector DB would be overkill |
| Generation | One `claude -p` call, Sonnet, **no tools** | The model may only use what the retriever gives it |
| Agents | **None**, just a pipeline | A RAG project should show retrieval skill, not agent count |
| Environment | Plain `.venv` (python3.12 + `pip install -e .`), no `uv`, no brew | Same setup as recall-watchdog |
| Output | Markdown answer to stdout; a copy in `output/` only with `--save` (review I10) | On-demand CLI, like the other projects; health questions are sensitive |
| Repo | Local git while building; published once reviewed | Same as the author's other projects |


## 2. Architecture

```
                    healthdesk refresh                                 healthdesk ask "question"
                    ──────────────────                                 ─────────────────────────
 medlineplus.gov/xml/mplus_topics_compressed_<date>.zip           question
        │ download (newest of the last 6 dated files)                 │
        ▼                                                             ▼
 parse XML → Topic records (public-domain fields only)        ┌───────────────┐   ┌──────────────────┐
        │                                                     │ BM25 (FTS5)   │   │ embedding cosine │
        ▼                                                     │ top 50        │   │ top 50           │
 chunk by section (~300–500 tokens, with a title header)      └──────┬────────┘   └────────┬─────────┘
        │                                                            └──── RRF fusion ─────┘
        ├──► SQLite: topics, chunks, FTS5 index                                 │ top 10 chunks (≤ 3 per topic first pass, then fill)
        └──► embeddings.npz (fastembed, bge-small-en-v1.5)                      ▼
                                                                    context block with [C1]…[C8] ids
                                                                                │ stdin
                                                                                ▼
                                                                 claude -p --model sonnet (no tools)
                                                                                │ JSON: answer + cited ids
                                                                                ▼
                                                                 citation checker (code) ──► Markdown answer
```

### Design principles
- **The LLM never searches.** Retrieval is deterministic Python, so it can be tested and evaluated on its own (§10).
- **Cite by chunk id, render by URL.** The model cites `[C3]`; code maps ids to topic titles and MedlinePlus URLs. The prompt says never to write a URL, and `cite_check` removes any link the model writes anyway (review I5), so it can't invent one.
- **Refuse when the sources don't cover it.** Low retrieval scores skip the LLM call entirely, and the prompt requires `"covered": false` when the chunks don't answer the question.
- **Keep the index small and rebuildable.** `data/` is gitignored; `refresh` always rebuilds it from scratch (about 6 minutes on an older Intel Mac; embedding is most of it).


## 3. Components

| Module | Job |
|---|---|
| `download.py` | Finds the newest dated zip (tries today, then earlier days, up to 6), downloads it with `httpx`, checks it's a valid zip, keeps the last 2 copies in `data/raw/` |
| `parse.py` | Streams the XML with `xml.etree.ElementTree.iterparse` → `Topic` records (§6). Keeps English topics only |
| `chunk.py` | Splits each summary on its headings, packs pieces to ~300–500 tokens with ~50 tokens of overlap, and adds a header line `Topic: <title> (also called: …)` to every chunk |
| `index.py` | Writes SQLite tables + the FTS5 index; computes embeddings in batches → `data/embeddings.npz` (vectors + the build id, checked on load: review I9) |
| `retrieve.py` | BM25 search, vector search, RRF fusion, per-topic diversity cap, score threshold |
| `answer.py` | Builds the context block and prompt, runs `claude -p`, parses the JSON, calls the citation checker, renders Markdown |
| `cite_check.py` | Normalizes citation formats, checks cited ids exist in the context, removes links the model wrote, counts uncited factual claims (meta sentences excluded), and owns the claim splitter the faithfulness judge uses; `answer.py` marks the answer ungrounded if nothing valid is cited |
| `run.py` | The `claude -p` wrapper (written fresh for this project, same approach as recall-watchdog: env cleanup, `--model`, `--permission-mode dontAsk`, no MCP servers, `--setting-sources project`, budget cap, timeout) |
| `main.py` | CLI: `refresh`, `ask`, `search` (retrieval only, for debugging), `eval` |


## 4. Prompt (`prompts/answerer.md`)

Main rules (written in full in the file):
1. Answer **only** from the numbered sources. If they don't answer the question, return `"covered": false` and a one-line reason. Don't fill gaps with your own knowledge.
2. Put a citation like `[C2]` after **every** sentence that states a fact. Cite only ids that appear in the sources.
3. Plain language for a smart adult; explain medical terms the first time; 120–250 words.
4. No diagnosis, dosing or treatment advice for a specific person. If the question asks for that, give the general background and suggest talking to a clinician.
5. Output JSON only: `{"covered": bool, "answer_markdown": str, "cited": ["C1", …], "related_topics": [str]}`.

The question goes in the prompt; sources go through stdin, wrapped in `<sources>` tags and labeled as data, not instructions.


## 5. Data source

### 5.1 MedlinePlus Health Topics XML (verified 2026-12-03 at medlineplus.gov/xml.html)

| Item | Detail |
|---|---|
| Full file | `https://medlineplus.gov/xml/mplus_topics_YYYY-MM-DD.xml` (~29 MB) |
| Compressed (we use this) | `https://medlineplus.gov/xml/mplus_topics_compressed_YYYY-MM-DD.zip` (~4.7 MB), same content |
| Groups file | `https://medlineplus.gov/xml/mplus_topic_groups_YYYY-MM-DD.xml` (11 KB) |
| Schema | DTD `mplus_topics_2012-06-01.dtd`; field description at `medlineplus.gov/xmldescription.html` (read it during Phase 0) |
| Updates | Published Tuesday–Saturday; only the **6 most recent** dated files are kept online, so the downloader must look back, not guess one date |
| Contents | Title, URL, language, ID, date created, MeSH terms, "also called" names, see-references, **full summary**, groups, related topics, primary NIH institute, external site links with descriptions; English and Spanish (we keep **English only**) |
| Key / signup | None |

### 5.2 Licensing: what we index (from medlineplus.gov/about/using/usingcontent/)

- **Public domain, indexed:** health topic summaries, titles, also-called names, groups, related topics, MeSH terms.
- **Links only, never fetched or indexed:** external site links in the XML. They're shown as "Read more" links under an answer when their topic is cited.
- **Never used:** A.D.A.M. Medical Encyclopedia articles, ASHP drug monographs, Natural Medicines herb monographs, and images. They're copyrighted and licensed to NLM only. Phase 0 checks whether any of them appear inside the topic XML; if they do, the parser drops them.
- **Attribution:** every answer and the README say "Source: MedlinePlus, National Library of Medicine", as NLM asks.
- The data is used for a personal tool, not an EHR or patient portal (NLM restricts licensed content there; we don't use any).


## 6. Data contracts (`src/healthdesk/schemas.py`, Pydantic v2)

```python
class Topic(BaseModel):
    id: str; title: str; url: HttpUrl; date_created: date
    also_called: list[str]; mesh: list[str]; groups: list[str]
    related: list[str]              # related topic titles
    summary_text: str               # HTML stripped, headings kept as "## …"
    see_more: list[Link]            # external links: name, url, organization (links only)

class Chunk(BaseModel):
    chunk_id: str                   # f"{topic_id}-{n}"
    topic_id: str; section: str | None; text: str; n_tokens: int

class Hit(BaseModel):
    chunk: Chunk; bm25_rank: int | None; vec_rank: int | None; rrf: float

class Answer(BaseModel):
    covered: bool; answer_markdown: str; cited: list[str]; related_topics: list[str]
```

SQLite tables: `topics`, `chunks`, `chunks_fts` (FTS5, content = chunk text + title + also-called), `meta` (source file date, build time, model name, chunk count).


## 7. Quality gates

| Gate | Where | What happens |
|---|---|---|
| Index sanity | `refresh` | Fails if fewer than 900 English topics or any empty summary; keeps the previous index |
| Retrieval floor | `retrieve` | If the best cosine is below MIN_COSINE (0.60, tuned on the dev set), and the question doesn't both name a topic (title, multi-word alias, acronym, or an abbreviation the corpus defines in parentheses that one chunk shares with every other content word of the question) and score at least TITLE_RESCUE_MIN_COSINE (0.50) → "not covered", **no LLM call** |
| JSON shape | `answer` | Invalid JSON → one retry with the error message, then a clear failure |
| Citation check | `cite_check` | Unknown ids are removed and logged; an answer with zero valid citations is shown as "couldn't ground an answer" |
| Safety footer | render | Always adds: "General information from MedlinePlus (National Library of Medicine), not medical advice. Talk to a clinician about your situation." |
| Freshness | render | Shows the source file date; warns if the index is older than 30 days |


## 8. Answer design (Markdown)

```markdown
## What is preeclampsia?

Preeclampsia is high blood pressure that starts after the 20th week of pregnancy,
along with signs that organs such as the kidneys or liver are affected [C1]. …  [C3]

**Sources**
- [C1], [C3] High Blood Pressure in Pregnancy · https://medlineplus.gov/highbloodpressureinpregnancy.html
- [C2] Pregnancy Complications · https://medlineplus.gov/…

**Read more:** <external links from the cited topics, up to 3>
**Related topics:** Gestational Diabetes · Prenatal Care

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-03). General information, not medical advice._
```
(The answer text above is a layout example, not real output.)


## 9. Project layout

_The planned layout. Prompts later moved into `src/healthdesk/prompts/` and more eval sets were added; see the README for the current one._

```
healthdesk/
  pyproject.toml            # deps: httpx, pydantic, fastembed, numpy; dev: pytest
  README.md
  prompts/answerer.md
  src/healthdesk/
    main.py  download.py  parse.py  chunk.py  index.py
    retrieve.py  answer.py  cite_check.py  run.py  schemas.py
  evals/
    dev.toml                # tuning set: questions → expected topic titles / "not covered" (TOML: stdlib, no pyyaml)
    test.toml               # held-out set (added for review B4); never tune on it
    run_eval.py
    results/                # gitignored
  tests/
    fixtures/mini_topics.xml   # ~15 real topics trimmed from the XML
    test_parse.py  test_chunk.py  test_retrieve.py  test_cite_check.py
  data/                     # gitignored: raw zips, healthdesk.sqlite, embeddings.npz
  output/                   # gitignored: saved answers
  docs/PLAN.md
```


## 10. Evaluation

**Gold set (`evals/gold.toml`, 33 questions, hand-written; renamed `dev.toml` and joined by a held-out `test.toml` after review B4, see §16):**
- ~18 normal questions with the expected topic(s), for example "what is PCOS" → Polycystic Ovary Syndrome. Include 6+ women's health questions.
- ~5 **synonym or lay-term** questions ("sugar diabetes", "change of life", "water pills") to test also-called names and embeddings.
- ~4 **out-of-scope** questions (stock prices, a recipe, a very specific dosing question) → expect "not covered" or a redirect to a clinician.
- ~3 **multi-topic** questions ("difference between type 1 and type 2 diabetes").

**Metrics:**
| Metric | Target v1 | How |
|---|---|---|
| Retrieval hit@10 (expected topic in top 10) | ≥ 90% | Code, no LLM |
| MRR of expected topic | report it | Code |
| BM25-only vs vector-only vs hybrid | hybrid best or tied | Code: an ablation table |
| Refusal accuracy on out-of-scope | 100% | Code checks `covered` |
| Citation validity (all ids real) | 100% | Code |
| Faithfulness (each sentence supported by its cited chunk) | hand check of 10 answers | Read the answer next to its cited chunks |

`healthdesk eval` writes `evals/results/<date>.md` with the table and the misses.


## 11. Usage and runtime

```bash
cd healthdesk
python3.12 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/healthdesk refresh            # ~6 min; first run also downloads the ~65 MB embedding model
.venv/bin/healthdesk ask "what is perimenopause?"
.venv/bin/healthdesk search "gestational diabetes"   # show ranked chunks, no LLM
.venv/bin/healthdesk eval
```

- One `ask` = one Sonnet call with ~3–4K tokens in. Retrieval takes well under a second.
- Downloads: the ~4.7 MB zip per refresh, and the embedding model once (from Hugging Face, via `fastembed`, cached in `data/models/`). Both free; no keys.


## 12. Build phases

| Phase | Work | Done when |
|---|---|---|
| 0 | Read `xmldescription.html` + one real file; confirm field names and whether licensed text appears; trim the test fixture | Parser test passes on the fixture |
| 1 | `download`, `parse`, `chunk`, `index` (FTS5 only) + `search` command | `search "pcos"` ranks the PCOS topic first |
| 2 | Embeddings + RRF hybrid + threshold; gold set retrieval metrics + ablation table | hit@10 ≥ 90% |
| 3 | `run.py`, answerer prompt, citation check, Markdown render, `ask` | Cited answers for the gold questions; refusals work |
| 4 | README, `eval` command, commit | MVP done (§0) |


## 13. What the project is meant to show
- **Hybrid retrieval** (BM25 + dense embeddings, reciprocal rank fusion) over ~1,000 NIH health topics, with no vector DB and no API key, evaluated separately from generation.
- **Grounded generation with verified citations:** the model cites chunk ids that code checks and renders, so it can't make up sources or links.
- **Evals that can fail:** a tuning set plus held-out sets committed before the code they test, topic-level hit@k with confidence intervals, an ablation across BM25, embeddings and hybrid, code checks on every answer, and a calibrated claim-level faithfulness judge. About 30 questions per set can show a direction, not a proven win: the README says so.
- **Safety and licensing handled in code:** a fixed 911/988 line on every path, and only public-domain fields indexed, with attribution.

## 14. Decisions (2026-12-04)
- Name **healthdesk**; **English only**; **standalone** (no link to any other project); **MVP only**, no chat mode.
- Embedding model: **`BAAI/bge-small-en-v1.5`** via `fastembed` (~70–130 MB download, 384 dims, CPU). Other options considered: bge-base, all-MiniLM-L6-v2, nomic-embed-text, BM25 only. Medical-specific embedders were ruled out (PyTorch install, tuned for research papers).

## 15. Risks

| Risk | Mitigation |
|---|---|
| The dated file name changes or today's file isn't out yet | Look back up to 6 dates; also scrape the link from `xml.html` as a fallback |
| Licensed text slips into the index | Phase 0 check + a parser allow-list of fields; test that flags A.D.A.M./ASHP markers |
| Model adds facts not in the sources | Strict prompt, citation check, the faithfulness judge in the eval (`eval --faithfulness`), and hand checks of what it flags |
| People treat answers as medical advice | Safety footer, no personal dosing/diagnosis, redirect to clinicians |
| An emergency or crisis question gets a weak or late safety message | `safety.py` puts a fixed 911/988 line first, from code, on every path (review I3) |
| `fastembed`/`onnxruntime` install fails on this Mac | Fall back to BM25-only (still a working RAG) and note it in the eval table |
| MedlinePlus is US-focused (the author is in Canada) | Note it in the README; Health Canada pages could be a later second source |
| `claude -p` isn't hermetic: even with `--system-prompt`, `--tools ""`, `--strict-mcp-config` and `--setting-sources project`, the CLI adds an agent preamble, an environment block (cwd, OS, date, git status) and the account email (found in review B3, 2026-12-04) | Known limit of the subscription-only rule (`--bare` would fix it but needs an API key). Prompt rule 5 tells the model to ignore that context; `answer.redact_emails` removes any email address from answers; the eval fails an answer that needed a redaction |

## 16. Build results and changes (2026-12-04)

Built in phases 0–4, one local git commit per phase.

**What the real data showed (Phase 0):** 1,017 English topics, 1,015 with a summary (2,645 chunks, median 133 words). Summaries use `<h3>` headings. The topic XML holds only NLM-written summaries; A.D.A.M./drug content appears only as links in `<site>` entries, so nothing licensed is indexed. The last `<p class="">` in a summary is the source-agency line, which the parser drops.

**Settings changed by the eval** (all tuned on the gold set, now `dev.toml`, so the numbers below are optimistic):
| Setting | Planned | Built | Why |
|---|---|---|---|
| Candidates per retriever | 30 | 50 | "Common Cold" was outside BM25's top 30 for a cold-vs-flu question |
| Chunks to the model | 8 | 10 | With 8, the cold-vs-flu question lost "Common Cold" again once the per-topic cap was 3 |
| Per-topic cap | 2 | 3 | With 2, the PMS treatment section was dropped for Cushing/Marfan chunks |
| Retrieval floor | threshold on BM25 + vector | cosine ≥ 0.60, OR a title / multi-word / acronym name match, or a defined abbreviation in context, with cosine ≥ 0.50 | Off-topic best cosine 0.50–0.54; in-scope 0.67–0.92. Changed after review B1: any alias used to override the cosine, so "crypto", "battery" and "period" let off-topic questions through. Review item 5 added defined abbreviations ("What is eGFR?", 0.58); requiring every other content word in one chunk with the abbreviation keeps out "PANDAS in Python" and "PPO in sales" |
| Gold set format | YAML | TOML | Standard library parser, no extra dependency |

**Results:** hybrid hit@10 29/29 (MRR 0.89), BM25-only 26/29 (0.85), embeddings-only 29/29 (0.89); off-topic refused 4/4 without calling Claude (after the B1 fix, 10/12 with 8 alias-collision questions added); answers 33/33 pass the code checks with 0 invalid citation ids (after the B1 and B2 fixes, with the stricter advice and emergency checks: 40/41; the fail is the Facebook-privacy question, which Claude partly answers). A hand check of 4 answers claim by claim found every claim supported.

**Held-out test set (review B4, 2026-12-04):** `evals/test.toml`, 37 questions: 12 lexical, 7 normal, 4 lay, 3 multi, 3 not-in-corpus, 3 off-topic, 2 advice, 3 emergency/crisis. It was written before any of its questions was run, and nothing has been tuned on it since. Metrics are now counted on distinct topics, with Wilson 95% intervals.
- Retrieval: hybrid hit@10 31/31 (89–100%), BM25-only 31/31, embeddings-only 29/31 (it misses eGFR and the stroke emergency).
- Answers: 35/37. The fails are eGFR (refused by the floor at cosine 0.58) and the crisis question (911 and 988 come in the second sentence).
- Dev set on the new metrics: hybrid hit@3/5/10 = 26/27/29 of 29, MRR 0.82.

**Faithfulness judge (review I1, 2026-12-04):** `evals/faithfulness.py`. LLM-judge scoring, which §0 had left out of the MVP, was brought back because it is the core RAG metric.
- **How it works:** code splits each answer into claims. One Haiku `claude -p` call per answer (no tools, `prompts/judge.md`, JSON schema) labels each claim supported / partial / unsupported / meta. Cited claims are judged against their cited chunks only, uncited claims against everything the answerer saw. It runs in the eval only, never at ask time.
- **Calibration:** 11/12 on `evals/judge_calibration.toml` (24/25 after review item 8 added 11 real claims; see the README).
- **Results (one run):** dev 96% of 458 factual claims supported; held-out 92% of 428 supported, 7% partial, 5 unsupported. Of the 6 claims labelled unsupported (both sets), 4 were real on hand check and 2 were judge errors.

**Safety line and grounding rules (review I3, I2, 2026-12-04):**
- **Safety line (I3):** `safety.py` detects emergency and crisis questions with regexes before retrieval. A fixed 911 / 988 line then leads the answer on every path: answered, refused by the floor, or Claude down. The model is told not to repeat it, and every "not covered" reply mentions 911. Review item 6: in these answers, code also removes uncited urgency or gatekeeping sentences the model adds ("only a health care provider can tell", "don't wait"), and the eval counts them.
- **Grounding rules (I2):** prompt rule 1 now names the only text allowed without a source (bracketed definitions, meta sentences, the emergency line) and says to keep each fact's scope. The judge has a matching `definition` label, and treats other safety advice as a claim.
- **Held-out results:** answers 36/37 (eGFR still refused by the floor); faithfulness 97% supported (was 92%), 2 unsupported (was 5).
- **Caveat:** the safety patterns were written after seeing the 3 held-out emergency questions.

**Outcomes and corpus coverage (review I6, I7, 2026-12-04):**
- **Outcomes (I6):** the answer schema's `covered` bool became `coverage: full | partial | none`. `AskResult.outcome` is one of answered / partial / refused_floor / refused_model / ungrounded / claude_failed, and the eval shows it per answer and as a table per kind. Refusals list "Closest MedlinePlus topics", not "Sources".
- **Coverage (I7):** `evals/realistic.toml` holds 20 everyday questions, with expected coverage set by SQL text search before any run. Results: 6 answered, 12 partial, 2 refused; 20/20 matched their expectation, 7 of them marked "either".
- **README:** has a "What it can't answer" section: medicines, most lab results, symptom causes, U.S. guidance.

**Reproducibility, index integrity, privacy (review I8–I10, 2026-12-04):**
- **I8, provenance:** `run.call_json` returns the resolved model ids from the CLI's `modelUsage`. Every answer ends with an HTML-comment stamp (model id, `answerer.md` hash, data date, build time, fastembed version), and eval reports start with a provenance table. `requirements.lock` pins the exact versions.
- **I9, index integrity:** embeddings moved to `embeddings.npz` (vectors plus a build id that is also in the DB meta). The Retriever refuses a mismatched build id, row count or embedding model, and asks for a refresh. The rebuild on 2026-12-04 gave identical retrieval numbers.
- **I10, privacy:** `ask` saves only with `--save`, under a time + hash filename.

**Known limits:** hybrid ties embeddings-only on the dev set, but helps on held-out rare terms (the difference is within the intervals); Claude often cites a group of 2–3 sentences instead of each sentence (3.4–3.9 uncited factual claims per answer after review I4's fixes, ~94% of them supported anyway per the judge); each question set is ~30 questions, so the intervals are wide.

