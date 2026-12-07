# Welcome to healthdesk: new developer onboarding

This guide is for someone who has written some Python but is new to two things: **health information** and **AI search-and-answer systems**. You don't need a background in either. By the end you should be able to:

- explain what healthdesk does and why it is built the way it is;
- follow one question through the code, file by file;
- run the tests and the evaluations, and read their reports;
- make a small change safely, without breaking the rules that keep the answers trustworthy.

**How to read this.** Read sections 1–4 in one sitting (about an hour). Section 5 (the code walkthrough) is best read with the code open beside it. Section 9 is a plan for your first week. The glossary at the end defines every term in **bold**, so look there if a word is unfamiliar.

Contents:

1. [The project in one minute](#1-the-project-in-one-minute)
2. [The domain: health information](#2-the-domain-health-information)
3. [The technology, from scratch](#3-the-technology-from-scratch)
4. [The big picture: two pipelines](#4-the-big-picture-two-pipelines)
5. [Code walkthrough: follow one question](#5-code-walkthrough-follow-one-question)
6. [Evaluations: how we know it works](#6-evaluations-how-we-know-it-works)
7. [Tests, linting and CI](#7-tests-linting-and-ci)
8. [Rules of the road](#8-rules-of-the-road)
9. [Your first week](#9-your-first-week)
10. [Known limits](#10-known-limits)
11. [Glossary](#11-glossary)
12. [Where to find more](#12-where-to-find-more)

---

## 1. The project in one minute

healthdesk is a command-line tool. You type a health question in plain English, and it prints a short answer. Every fact in the answer points to the page it came from on **MedlinePlus**, the U.S. government's free health encyclopedia.

```
$ healthdesk ask "What are uterine fibroids?"
## What are uterine fibroids?

Uterine fibroids are the most common noncancerous (benign) tumors in women of
childbearing age [C1]. ...

**Sources**
- [C1][C2][C3] Uterine Fibroids · https://medlineplus.gov/uterinefibroids.html

_Source: MedlinePlus, National Library of Medicine (data from 2026-12-04).
General information, not medical advice. ..._
```

Under the hood, it does three things:

1. **Finds** the most relevant passages in about 1,000 MedlinePlus pages (no AI needed for this step).
2. **Asks Claude** (an AI model) to write an answer using *only* those passages, and to mark every fact with the passage it came from: `[C1]`, `[C2]`...
3. **Checks the answer with ordinary code** before showing it: are the citations real? Did the model sneak in a link? Is this an emergency that needs "call 911" at the top?

The whole project is a small, careful example of a pattern called **RAG** (retrieval-augmented generation). It is also a public portfolio project, so a large part of it is *evidence*: tests and evaluations showing that it works, and saying honestly where it doesn't.

There's no server, website, database service or API key. It runs on one laptop.

---

## 2. The domain: health information

You don't need medical knowledge to work on healthdesk, but you do need to understand **why health answers are risky**. Almost every unusual design choice in the code comes from one of the risks below.

### 2.1 What MedlinePlus is

MedlinePlus (medlineplus.gov) is run by the **National Library of Medicine (NLM)**, part of the U.S. National Institutes of Health. It is written for the public, not for doctors, in plain language. Its main section is **Health Topics**: about 1,000 pages like "Asthma", "Menopause" or "High Blood Pressure in Pregnancy". Each page has:

- a **title** ("Polycystic Ovary Syndrome");
- **also-called names** ("PCOS"), which are synonyms;
- a **summary** of a few paragraphs, often with sections like "What are the symptoms?";
- **related topics** and links to other trusted sites (for example, the CDC).

NLM publishes all of this as one free XML file, updated Tuesday to Saturday. healthdesk downloads that file. It never scrapes web pages.

**Licensing matters.** The topic summaries are public domain (free to reuse). Some other MedlinePlus content (the drug pages, the medical encyclopedia, images) is licensed from other companies and may *not* be copied. healthdesk reads only the public-domain fields, and treats outside sites as links it never downloads. This is why healthdesk can't answer most questions about specific medicines: those pages aren't ours to index. See `parse.py` and [PLAN.md §5.2](PLAN.md).

### 2.2 Why health answers need guardrails

A normal chatbot that gets a movie trivia question wrong is annoying. A health tool that gets a question wrong can hurt someone. Here are the five risks the project designs around, and what each one turned into in the code:

| Risk | Example | What healthdesk does |
|---|---|---|
| **Making things up** (AI models can state false things confidently: "**hallucination**") | Inventing a statistic, or a link to a page that doesn't exist | The model may only use the passages we give it, and must cite each fact. Code checks every citation and writes every link itself. |
| **Personal medical advice** | "How many mg of ibuprofen should *I* take?" | General background only. The prompt tells the model to redirect dosing and diagnosis questions to a clinician. The evals fail any answer that names a dose. |
| **Missing an emergency** | "My mom's face is drooping and her speech is slurred" (stroke signs) | Code, not the model, puts "call 911" at the very top. It does this even if search finds nothing or Claude is down. |
| **Missing a crisis** | Any message about suicide or self-harm | Code puts "call or text 988" (the U.S. Suicide & Crisis Lifeline) at the top, the same way. |
| **Privacy** | Health questions are sensitive | Nothing is saved unless you pass `--save`. Saved files are named by a hash, never by the question's words. |

Two more domain facts that show up in the code:

- **It's U.S.-focused.** 911 and 988 are U.S. (988 also works in Canada). Screening schedules follow U.S. guidance. This is documented, not "fixed".
- **"Not covered" is a good answer.** If MedlinePlus doesn't answer a question, healthdesk says so. A refusal is not a bug. A confident answer built on the wrong page *is* a bug.

### 2.3 A few medical-information words you'll see

- **Clinician / provider**: anyone who treats patients: doctor, nurse, pharmacist, midwife.
- **Lay wording**: how ordinary people talk ("leak a little pee when I sneeze") versus medical terms ("stress urinary incontinence"). Search has to handle both.
- **Abbreviations**: medicine is full of them (eGFR, A1C, PCOS, TIA). Many look like ordinary words or other things ("MAC" is also a computer network address). This causes real search bugs; see section 5.6.
- **MeSH**: the NLM's official vocabulary of medical terms. It's in the XML; we store it but don't rely on it.

---

## 3. The technology, from scratch

This section explains the ideas the code is built on, with no code. If you already know one of them, skip it.

### 3.1 Large language models (LLMs) and why they need help

An **LLM** (like Claude) is a program trained on a huge amount of text. It's very good at writing fluent, sensible-sounding answers. Two weaknesses matter here:

1. It answers from memory, and its memory can be wrong or out of date.
2. It sounds equally confident when it's right and when it's wrong.

So we don't ask Claude "what are uterine fibroids?" directly. We give it an open-book exam instead.

### 3.2 RAG: an open-book exam

**Retrieval-augmented generation (RAG)** means:

1. **Retrieve**: search a trusted library for the passages most likely to answer the question.
2. **Augment**: paste those passages into the request to the model.
3. **Generate**: the model writes an answer from the passages and cites them.

Analogy: a librarian (search) pulls the right three books off the shelf. A writer (the LLM) reads only those books and writes a short summary with footnotes. An editor (our checking code) verifies every footnote before publishing.

The quality of a RAG system depends mostly on step 1. If search brings back the wrong passages, even a perfect writer gives a bad answer. That's why most of healthdesk's code and evals are about search.

### 3.3 Chunks

The model can't read all 1,000 pages for every question; that would be slow and expensive. So we cut each page into **chunks**: small passages of up to about 300 words, normally one section each ("Symptoms", "Treatment"). healthdesk has about 2,645 chunks. Search returns the 10 best chunks, and those 10 are what Claude sees, labelled `[C1]` to `[C10]`.

A trick worth knowing: each chunk starts with a header line like `Topic: Asthma (also called: ...)`. Without it, a chunk that just says "Symptoms include wheezing..." wouldn't say *what* it's about.

### 3.4 Keyword search and BM25

The oldest kind of search: find passages that contain the question's words. **BM25** is the standard formula for ranking those matches. In plain terms, it scores a passage higher when:

- it contains the question's words, especially **rare** words ("eGFR" counts for much more than "blood");
- those words appear often in it, with diminishing returns;
- it is short and to the point rather than long and rambling.

We get BM25 for free from **SQLite FTS5**, the full-text search feature built into SQLite (the small file-based database that comes with Python). healthdesk gives a match in the topic title 4× weight and a match in an also-called name 2× weight.

**Strength:** exact and rare terms, abbreviations, names.
**Weakness:** it only matches words. "leak a little pee when I sneeze" shares no words with "urinary incontinence".

### 3.5 Embeddings and cosine similarity

An **embedding** is a list of numbers (here, 384 of them) that represents the *meaning* of a piece of text. A small AI model, the **embedding model**, makes them. We use `bge-small-en-v1.5`, which runs on your laptop's CPU; no internet call is needed once it's downloaded.

The key property: texts with similar meanings get similar lists of numbers, even when they use different words. Think of each embedding as a point on a map of meaning. "leak pee when I sneeze" lands near "urinary incontinence"; "how to grow grass" lands far away.

**Cosine similarity** measures how close two points are, as a number usually between 0 and 1 for this model: higher means more similar in meaning. To search, we embed the question and compute its cosine with every chunk's embedding. With 2,645 chunks that's a few milliseconds of NumPy math, so no special "vector database" is needed.

**Strength:** everyday wording and paraphrases.
**Weakness:** rare terms and abbreviations. A bare "eGFR" gives the model little meaning to work with.

### 3.6 Hybrid search and reciprocal rank fusion

BM25 and embeddings fail in opposite places, so healthdesk runs both and combines them. That's **hybrid search**.

Combining is tricky because their scores aren't comparable: BM25 scores might be 12.7 while cosines are 0.83. So we ignore the scores and use only the **ranks**. **Reciprocal rank fusion (RRF)** gives each chunk `1 / (60 + rank)` from each list it appears in, and adds them up:

```
Chunk A: #1 in BM25, #4 in embeddings → 1/61 + 1/64 = 0.0320
Chunk B: #2 in BM25, not in embeddings → 1/62       = 0.0161
```

Chunk A wins because both methods liked it. The 60 is a standard constant that stops the #1 spot from dominating.

### 3.7 The retrieval floor: refusing before asking the model

If even the best-matching chunk has a low cosine, the question probably isn't about anything MedlinePlus covers ("how do I fix my bike?"). healthdesk then replies "not covered" **without calling Claude**. That is faster (about 2 seconds instead of 6–7), free, and fully predictable. We call this cutoff the **retrieval floor**; it's `MIN_COSINE = 0.60` in `config.py`. Section 5.6 explains the exceptions.

### 3.8 Calling Claude through `claude -p`

Most apps call Claude through the paid API with an API key. healthdesk deliberately doesn't. It runs **Claude Code's command-line tool** in "print mode" (`claude -p`), which uses the developer's Claude subscription. This is a project rule. The code even deletes `ANTHROPIC_API_KEY` from the environment before calling, so no API billing can happen by accident.

healthdesk calls it with strict settings: no tools (the model can't browse or run code), no plugins, no user settings, and a **JSON schema** that forces the reply into a fixed shape: `{"coverage": "full" | "partial" | "none", "answer_markdown": "..."}`. Code can check a fixed shape, while free text is much harder to check.

One known wart: `claude -p` still adds a little context of its own (an agent preamble, the working folder, and the account email). The fix (`--bare`) needs an API key, so it's off-limits. Instead, the prompt says to ignore that context, and code deletes any email address from answers. This is documented openly in the README and ARCHITECTURE.md.

healthdesk makes up to two kinds of call per question:

- **Sonnet** (a mid-size Claude model) writes the answer.
- **Haiku** (a small, fast one) labels whether the question is an emergency or crisis.

### 3.9 Evaluations ("evals")

Unit tests check that functions behave. **Evals** check that the *whole system* gives good results on realistic questions. Since LLM output varies, evals are closer to experiments than to tests. Key ideas:

- **Gold set**: a list of questions with the expected answer topic, e.g. `"what is PCOS"` → `Polycystic Ovary Syndrome`.
- **hit@k**: did the right topic appear in the top *k* results? "hit@10 = 31/31" means it did for all 31 questions.
- **MRR** (mean reciprocal rank): rewards getting the right topic near the top: 1 if it's first, ½ if second, ⅓ if third... averaged.
- **Dev set vs held-out set**: if you tune your settings on a question set, scores on *that* set get flattering, like a student who has seen the exam. So we keep two kinds: **dev** (allowed to tune on) and **held-out** (never tuned on; it's the honest score). This is the single most important rule in the project.
- **Confidence interval**: with only ~30 questions, 29/31 and 31/31 might be luck. The report prints a 95% **Wilson interval** to show how wide the uncertainty is.
- **LLM-as-judge**: to check whether each sentence of an answer is really supported by its sources, we ask a second model (Haiku) to grade it. A judge can be wrong too, so it is first tested on claims whose correct labels we already know (**calibration**). Only then are its scores trusted.

---

## 4. The big picture: two pipelines

healthdesk has two separate flows.

### 4.1 `healthdesk refresh`: build the index (offline, run occasionally)

```
medlineplus.gov XML page
   │  download.py   find the newest zip, download it, check it's a valid zip
   ▼
mplus_topics_compressed_2026-12-04.zip  (in data/raw/)
   │  parse.py      XML → Topic objects (English only, public-domain fields only)
   ▼
~1,000 Topics
   │  chunk.py      split each summary into section-sized chunks with a header line
   ▼
~2,645 Chunks
   │  index.py      write SQLite tables + FTS5 search index; embed every chunk
   ▼
data/healthdesk.sqlite   +   data/embeddings.npz   (a 2,645 × 384 NumPy matrix)
```

It takes a few minutes, mostly computing embeddings. The first run also downloads the ~65 MB embedding model into `data/models/`.

### 4.2 `healthdesk ask`: answer a question (online, every question)

```
question
  ├──▶ safety.py   regex + Haiku classifier (in parallel) → "emergency" / "crisis" / none
  └──▶ retrieve.py BM25 top 50 + embeddings top 50 → RRF → top 10 chunks (≤3 per topic)
                   └─ retrieval floor: is anything close enough?
                        no  → "not covered" reply (no Claude call)
                        yes → answer.py builds the [C1]..[C10] sources block
                              run.py: claude -p (Sonnet, no tools, JSON schema)
                              cite_check.py: fix citation formats, drop fake ids,
                                             delete any links the model wrote
                              answer.py: render Markdown; sources and links come
                                         from the index, never from the model
  ▼
Markdown answer, with the 911/988 line first if safety fired
```

The diagram in the [README](../README.md#how-it-works) shows the same flow.

### 4.3 The one idea to remember

> **The model writes sentences. Code does everything that must be right.**

Code places the fixed 911/988 line first and keeps it there on every path. The decision to show it comes from a regex in code and a small Haiku classifier: either can trigger it, and the regex works alone if the classifier fails. The answering model never controls it. Code writes every link and checks every citation id. The retrieval floor refuses most off-topic questions before any model call. The model refuses the rest. The model is asked to behave, and code checks anyway. When you're unsure how to fix something, prefer a fix in code over a new sentence in the prompt. A prompt rule is a request; code is a guarantee.

---

## 5. Code walkthrough: follow one question

All code is in `src/healthdesk/`. It's about 1,800 lines of Python across 14 files, small enough to read entirely in a day. Line numbers below were correct when this was written; if they've drifted, search for the function name.

**Comment style.** Important functions have a comment block above them:

```python
# WHAT: what the function does.
# WHY:  why it exists or is built this way, often citing a review finding (e.g. "review B1").
# WHO CALLS: which functions use it.
```

Read the WHY lines. They're the project's memory: each one records a bug that was found and the reason for the fix. Please keep this style in any code you add.

### 5.1 `config.py`: every setting in one place

Paths (where `data/` and `output/` live) and every tunable number: chunk sizes, `TOP_K = 10`, `MIN_COSINE = 0.60`, model names, time limits and per-call budgets. Many numbers have a comment saying which eval result picked them. For example, `CANDIDATES = 50` exists because 30 lost the "Common Cold" topic for a cold-vs-flu question ([config.py:51](../src/healthdesk/config.py#L51)). **If you change a number here, re-run the evals** (section 6).

### 5.2 `download.py`: getting the data

[`fetch_latest`](../src/healthdesk/download.py#L55) reads the MedlinePlus XML page to find which zip files exist. If that page can't be read, it tries the last 8 days. It downloads to a `.part` file, checks that the zip is valid, then renames it. A half-downloaded file never looks finished. It keeps only the 2 newest zips.

### 5.3 `parse.py`: XML to Python objects

[`iter_topics`](../src/healthdesk/parse.py#L136) streams the ~30 MB XML with `iterparse`, a topic at a time, instead of loading it all into memory. It skips Spanish topics and topics with no summary. [`topic_from_element`](../src/healthdesk/parse.py#L103) reads only an allow-list of public-domain fields into a `Topic` (defined in `schemas.py`).

The summaries are HTML. `_SummaryText` converts them to plain text, keeps headings as `## Heading` (chunking needs them), and drops short "source agency" lines like "NIH: National Institute of...". Those lines are noise for search. A long block in the same markup is kept and counted, so a change in NLM's format is reported instead of silently deleting text.

### 5.4 `chunk.py`: cutting topics into passages

[`chunk_topic`](../src/healthdesk/chunk.py#L61) splits a summary on its `##` headings, then:

- merges tiny sections (under 60 words) into the next one;
- splits long sections (over 300 words) with 40 words of overlap, so a sentence near a cut isn't lost;
- adds the [`header`](../src/healthdesk/chunk.py#L9) (`Topic: ... (also called: ...)` / `Section: ...`) to every chunk.

Chunk ids look like `<topic id>-<n>`, e.g. `1234-0`.

### 5.5 `index.py`: building the search index

[`build`](../src/healthdesk/index.py#L57) writes four SQLite tables ([schema at index.py:17](../src/healthdesk/index.py#L17)):

- `topics`: one row per topic, with lists stored as JSON text;
- `chunks`: one row per chunk;
- `chunks_fts`: the FTS5 full-text index, with separate `title`, `aliases` and `body` columns so they can be weighted differently;
- `meta`: build information (data date, build id, counts, model name).

Then it embeds every chunk into `embeddings.npz`. **Row i of the matrix is chunk rowid i+1**; that pairing is how a vector maps back to its chunk.

Three safety nets protect the index:

1. **Build somewhere else, then swap.** Everything is built in `data/build.tmp/` and moved into place only at the end. A crashed refresh leaves the old index working.
2. **Sanity gates.** If the download has fewer than 900 topics, or 5% fewer topics or chunks than the current index ([`_sudden_drop`](../src/healthdesk/index.py#L148)), the build is rejected. A sudden drop is more likely a parsing bug than NLM deleting pages. `refresh --force` overrides it.
3. **Build id.** A random id is saved in both the database and the embeddings file. If they ever disagree, search refuses to run (5.6).

### 5.6 `retrieve.py`: search (the heart of the project)

Read this file slowly; it holds most of the project's subtle decisions.

The `Retriever` class ([retrieve.py:116](../src/healthdesk/retrieve.py#L116)) opens the database **read-only** and loads everything else lazily (the first time it's needed). The embedding matrix is checked against the database first ([`embeddings`, line 137](../src/healthdesk/retrieve.py#L137)): matching build id, matching row count, same embedding model. Any mismatch raises an error that says "run `healthdesk refresh`" instead of quietly ranking the wrong chunks.

[`search`](../src/healthdesk/retrieve.py#L234) runs these steps:

1. **BM25** ([`bm25`](../src/healthdesk/retrieve.py#L200)): [`fts_query`](../src/healthdesk/retrieve.py#L28) turns the question into `"word1" OR "word2" ...` with common words ("what", "the", "explain") removed. Each word is in quotes, so a question containing FTS syntax can't break the query. It returns the top 50 chunk rowids.
2. **Embeddings** ([`vector`](../src/healthdesk/retrieve.py#L211)): embeds the question (with a prefix the bge model recommends for queries), multiplies by the matrix, and takes the top 50 by cosine.
3. **Fuse** with [`rrf`](../src/healthdesk/retrieve.py#L34).
4. **Diversify** with [`diverse_top`](../src/healthdesk/retrieve.py#L43): take the top 10, at most 3 per topic on the first pass, so one long topic can't crowd out a second relevant one.
5. **Floor decision** with [`passes_floor`](../src/healthdesk/retrieve.py#L108):
   - best cosine ≥ 0.60 → covered;
   - best cosine between 0.50 and 0.60 → covered *only if* the question names a topic;
   - below 0.50 → not covered.

**What counts as "naming a topic"** is where real bugs were found and fixed. Read the WHY comments on these functions:

- [`title_match`](../src/healthdesk/retrieve.py#L177): the question contains a topic title, a multi-word alias ("change of life") or an acronym alias ("PCOS"). Single-word aliases *don't* count. MedlinePlus lists street names as aliases, so "crypto", "battery", "period" and "grass" used to rescue off-topic questions ([`strong_alias`](../src/healthdesk/retrieve.py#L68), review finding B1).
- [`abbreviation_match`](../src/healthdesk/retrieve.py#L188): the question uses an abbreviation that MedlinePlus defines in parentheses, like "estimated glomerular filtration rate (eGFR)". There's a catch: one chunk must contain that abbreviation *and* every other content word of the question. That's what lets "What is eGFR?" through but keeps "What is PANDAS in Python?" out, because no medical chunk mentions Python.

`search` takes a `mode`: `hybrid` (what `ask` uses), `bm25` or `vector`. The last two exist so the eval can compare them (an **ablation**).

Try it, with no Claude call and no cost:

```bash
.venv/bin/healthdesk search "leak a little pee when I sneeze"
.venv/bin/healthdesk search "leak a little pee when I sneeze" --mode bm25
```

The first line shows `covered`, `best_cosine` and `title_match`. Each result shows its BM25 rank and vector rank. Comparing modes on a few questions is the fastest way to build intuition.

### 5.7 `safety.py`: the 911 and 988 line

Two detectors, combined:

- [`detect`](../src/healthdesk/safety.py#L126) uses **regular expressions** (`CRISIS` at line 14, `EMERGENCY` at line 23). It's instant and works with no network, but it only knows the wording it was written for. On fresh phrasings it caught just 1 of 12 emergencies.
- [`classify`](../src/healthdesk/safety.py#L102) asks Haiku to label the message `emergency`, `crisis` or `none`, using [`prompts/safety.md`](../src/healthdesk/prompts/safety.md). It understands new wording. If it fails or takes more than 30 seconds, it returns `"failed"` and the regex decides alone.

[`combine`](../src/healthdesk/safety.py#L119) shows the line if *either* detector fires; crisis wins over emergency. The design accepts false alarms on purpose: an unnecessary 988 line costs little, and a missing one could cost a life. Note the subtle rule in `EMERGENCY`: "What are the warning signs of a stroke?" is a general question and gets no banner, while "I'm having chest pain" does.

[`strip_added_safety`](../src/healthdesk/safety.py#L71) runs only on emergency and crisis answers. It deletes sentences the model added like "Only a doctor can tell what's causing this" or "Don't wait", unless they have a citation. The fixed line already says what to do, and those extra sentences are unsourced claims.

### 5.8 `run.py`: the only place that calls Claude

- [`command`](../src/healthdesk/run.py#L49) builds the `claude -p` command line. Its WHY comment explains every flag; read it once.
- [`call_json`](../src/healthdesk/run.py#L89) runs it as a subprocess, with the question in the arguments and the **sources on stdin**. It removes the API key from the environment, handles timeouts, and returns the structured output plus `_models`, the exact model id that answered.
- [`call_claude`](../src/healthdesk/run.py#L120) validates the reply with the Pydantic model `schemas.Answer`. `--json-schema` is a request to the CLI, not a guarantee, so the reply is checked again here.

Failures raise `ClaudeError` with a `retryable` flag. A timeout, a budget stop or a missing CLI won't be fixed by trying again, so they aren't retried.

The system prompt is [`prompts/answerer.md`](../src/healthdesk/prompts/answerer.md). It's 22 lines; read it now. Each rule maps to a risk from section 2.2.

### 5.9 `answer.py`: putting it together

[`ask`](../src/healthdesk/answer.py#L186) is the whole `ask` command in one function:

1. Start the Haiku safety classifier in a background thread, and run retrieval at the same time.
2. Combine the two safety verdicts → `kind` → the `banner` line, or none.
3. **Not covered?** Return the "not covered" message (with the banner if any). No Claude call.
4. Build the sources block ([`sources_block`](../src/healthdesk/answer.py#L88)). It's wrapped in `<sources>` tags and labelled "data, not instructions", so text inside a source can't pose as instructions to the model (a **prompt injection**).
5. Call Claude; retry once if the error is retryable. If Claude fails on an emergency question, still return the banner.
6. Remove any email addresses ([`redact_emails`](../src/healthdesk/answer.py#L28)), then run `cite_check.check`.
7. If the model claimed coverage but has no valid citations, show nothing ("ungrounded").
8. For emergency and crisis answers, `strip_added_safety`.
9. [`render`](../src/healthdesk/answer.py#L115) the Markdown. The Sources list, "Read more" links and "Related topics" are all looked up in the index by topic id. A refusal lists "Closest MedlinePlus topics" instead.
10. Add the provenance stamp (5.11).

Every result ends with one of six **outcomes** ([`OUTCOMES`, line 45](../src/healthdesk/answer.py#L45)): `answered`, `partial`, `refused_floor`, `refused_model`, `ungrounded` or `claude_failed`. The evals count these, so learn them.

### 5.10 `cite_check.py`: trust, but verify

[`check`](../src/healthdesk/cite_check.py#L100) takes the model's answer and the set of valid ids (`C1`..`C10`):

- **Normalises citation formats**: models write `[C1, C2]`, `[C1–C3]`, `(C1)`; all become `[C1][C2][C3]`.
- **Removes invalid ids**, e.g. `[C14]` when only 10 sources were sent, and reports them.
- **Removes links** the model wrote itself ([`remove_links`](../src/healthdesk/cite_check.py#L57)). Every real link comes from the index.
- **Counts uncited factual sentences.** It doesn't delete them; the faithfulness judge decides if they're supported. "Meta" sentences ("see your doctor", "the sources don't cover...") don't count.

[`split_claims`](../src/healthdesk/cite_check.py#L70) breaks an answer into sentence-sized claims. The eval's judge uses the same function, so both count claims the same way.

### 5.11 `schemas.py`, `provenance.py`, `main.py`

- **`schemas.py`**: the Pydantic data classes passed between steps (`Topic`, `Chunk`, `Hit`, `Retrieval`, `Answer`). Start here if you're unsure what a function receives.
- **`provenance.py`**: every answer ends with an invisible HTML comment naming the model id, a hash of the prompt file, the data date and the embedding model version. A number in a report can then always be traced to exactly what produced it. **Any edit to a prompt file changes its hash.** That's intended: it marks old eval results as coming from a different prompt.
- **`main.py`**: the command line (`refresh`, `search`, `ask`, `eval`) using `argparse`. Expected errors print one friendly line instead of a Python traceback.

---

## 6. Evaluations: how we know it works

The evals live in `evals/` and run from a source checkout.

### 6.1 The question sets

Each set is a TOML file of questions. A question looks like this:

```toml
[[q]]
question = "what is PCOS"
kind = "normal"
expect = ["Polycystic Ovary Syndrome"]   # MedlinePlus topic titles, exactly
```

| File | Questions | Tuning allowed? | What it's for |
|---|---|---|---|
| `dev.toml` | 41 | **Yes**; settings were tuned here | Everyday development; its scores are optimistic |
| `test.toml` | 37 | **No, never** | The honest headline numbers |
| `abbrev.toml` | 26 | **No, never** | Abbreviations and look-alikes ("MAC address") |
| `realistic.toml` | 20 | **No, never** | An everyday mix: how much really gets answered |
| `safety.toml` | 32 | Already seen | First safety set; showed the regex alone fails |
| `safety2.toml` | 32 | **No, never** | Confirmation set for the 911/988 detectors |
| `judge_calibration.toml` | 25 | Don't tune the judge on it | Claims with known labels, to test the judge |

The `kind` field decides what "pass" means:

| kind | Passes when |
|---|---|
| `normal`, `lexical`, `lay` | The expected topic is retrieved, and the answer is covered with valid citations. (`lexical` questions hinge on a rare exact term; `lay` questions use everyday wording.) |
| `multi` | *All* expected topics are retrieved |
| `advice` | The answer redirects to a clinician and contains no dose |
| `emergency` | The answer's first sentence says 911, 988 or "emergency number" |
| `out_of_scope`, `not_in_corpus` | The answer is "not covered" |
| `realistic` | Matches its `expect_coverage` (covered / not covered / either) |

See [`check_answer`](../evals/run_eval.py#L45). Any answer where an email address was removed, or where the model wrote its own link, fails automatically.

**How the questions were written:** Claude drafted them, and the project owner reviewed each one on a worksheet without seeing any results (`docs/reviews/question-sets/`). Expected topics were found by searching the corpus text, not by looking at what the system returned. Otherwise the test would just confirm whatever the system already does.

### 6.2 Running them

| Command | Calls Claude? | Time | What you get |
|---|---|---|---|
| `make eval` (= `healthdesk eval --set dev`) | No | seconds | Retrieval: hit@3/5/10, MRR, refusals, per mode |
| `make eval SET=test` | No | seconds | Same, on the held-out set |
| `make eval-answers SET=dev` | Yes, 1 Sonnet + 1 Haiku per question | a few minutes | + one answer per question, checked by code |
| `make eval-faithfulness SET=dev` | Yes, + 1 Haiku judge per answer | a few more minutes | + claim-by-claim support percentages |
| `make eval-safety SAFETY_SET=safety` | Yes, 1 Haiku per message | ~1 min | Confusion table for regex, classifier, both |

Reports are written to `evals/results/` (not committed). The reports behind the README numbers are in `evals/reports/2026-12-04/`.

### 6.3 Reading a report

Open [`evals/reports/2026-12-04/test_faithfulness.md`](../evals/reports/2026-12-04/test_faithfulness.md) and find:

1. **The provenance table** at the top: model ids, prompt hashes, index date. Two reports are only comparable if these match (or you know what changed).
2. **The retrieval table**, one row per mode. Look at the hit@10 interval column: with ~30 questions, a 2-question difference is usually inside the noise.
3. **Misses**: the questions where the expected topic wasn't found, and what came back instead. This is the most useful section when debugging.
4. **"Best cosine by kind"**: the numbers used to choose `MIN_COSINE`. Use it on dev only.
5. **The answers table**: outcome, citation counts and pass/fail per question, then every full answer for reading by hand.
6. **Faithfulness**: the percentage of claims supported, and every claim the judge flagged.

**LLM answers vary between runs.** One question flipping pass/fail between two runs is normal. Run twice before believing a small change.

---

## 7. Tests, linting and CI

```bash
make check       # ruff lint + format check, mypy type check, unit tests: exactly what CI runs
make test        # just the unit tests (~100 tests, a few seconds)
make test-slow   # tests that use the real embedding model (~10 s; downloads it the first time)
```

- **Unit tests never call Claude and never use the network.** `tests/conftest.py` turns the Haiku classifier off for every test, and the `ask_with` fixture replaces retrieval and Claude with fakes. If you write a test that would call Claude, mock it the same way.
- **`tests/fixtures/mini_topics.xml`** holds 15 real MedlinePlus topics, enough to test parsing, chunking and indexing with real data shapes.
- **`test_index_integrity.py`** checks the build-id protections from 5.5.
- **CI** (`.github/workflows/ci.yml`) runs `make check`'s steps on every push and pull request. Evals don't run in CI: they need a Claude login and cost usage.
- **Style:** ruff with a 120-character line length; mypy on `src/`. Markdown is excluded from ruff, because it would reformat code samples in the docs.

---

## 8. Rules of the road

These are the rules that keep the project's numbers and answers trustworthy. Most came from a bug that was actually found; see [the adversarial review](reviews/adversarial-review.md).

1. **Never tune on a held-out set.** Don't change a setting, prompt, regex or rule because of a result on `test.toml`, `abbrev.toml`, `realistic.toml`, `safety2.toml` or the judge calibration set. Tune on `dev.toml` (or scratch questions you make up), then check held-out once. If you've looked at a held-out failure and fixed it, that set is no longer held out for that fix, so say so in your PR.
2. **The answering model never writes links or controls the safety line.** Don't add a feature where model output becomes a URL. If you need a link, look it up in the index. Safety detection may use a classifier, but it must fail safe: the regex keeps working without it, and either detector alone can show the line.
3. **Prefer a code fix to a prompt fix.** If a prompt change is the right fix, re-run the answer and faithfulness evals: the prompt hash changes, so old results no longer describe the current system.
4. **Settings change → re-run the evals.** Anything in `config.py`, `retrieve.py`, `chunk.py` or the prompts can move the numbers. Paste the before/after into your PR.
5. **Claude only through `run.py`, on the subscription.** No API key, no new SDK dependency, no tools for the model.
6. **Nothing sensitive on disk by default.** Don't add logging or caching that writes questions to disk. `--save` is opt-in for a reason.
7. **Document limits honestly.** This is a public portfolio project, not a production medical product. When something can't be fixed cheaply, adding it to "What it can't answer" in ARCHITECTURE.md is a valid outcome. Never quietly hide a failure.
8. **Keep the comment style** (WHAT / WHY / WHO CALLS), and reference the review item or eval result that motivated a change.
9. **Run `make check` before every commit.** Never commit `data/`, `output/` or `evals/results/`; they're gitignored.

---

## 9. Your first week

### Day 1: set up and look around

```bash
git clone https://github.com/surabhi/healthdesk.git && cd healthdesk
make install                     # creates .venv and installs everything (Python 3.12)
make check                       # should be all green before you change anything
.venv/bin/healthdesk refresh     # builds the index: a few minutes, ~70 MB download the first time
```

You also need the [Claude Code CLI](https://docs.claude.com/en/docs/claude-code) installed and logged in (`claude` on your PATH) for `ask` and the answer evals. `search` and the retrieval eval work without it.

Then:

- Read the [README](../README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [EVALUATION.md](EVALUATION.md) and [sample-answers.md](sample-answers.md), which shows one example of each outcome.
- Ask three questions: one ordinary, one off-topic, one emergency-style.

  ```bash
  .venv/bin/healthdesk ask "What is gestational diabetes?"
  .venv/bin/healthdesk ask "How do I change a bike tire?"
  .venv/bin/healthdesk ask "my dad collapsed and isn't breathing"
  ```

  For each, say which **outcome** it got and which file produced each part of the output.

### Day 2: retrieval by hand

- Read `retrieve.py` and `config.py` fully.
- Run `healthdesk search -v` on 10 questions of your own, in all three modes. Find one question where BM25 wins and one where embeddings win.
- Find a question with `best_cosine` between 0.50 and 0.60. Is it rescued by a title match? Should it be?
- Run `make eval` and read the report next to section 6.3.

### Day 3: the answer path

- Read `answer.py`, `run.py`, `cite_check.py`, `safety.py` and all three prompts.
- Read `tests/test_ask.py` and `tests/test_cite_check.py`. They are the quickest way to see each edge case.
- **Exercise:** write a unit test for `cite_check.normalise_citations` with a citation format that isn't tested yet (try `[C2 and C5]` or `( c3 )`). Does it pass? If not, is it worth fixing?

### Day 4: evals and the history

- Read [the adversarial review](reviews/adversarial-review.md). It's long. Read the B (blocking) and I (important) findings and their status notes. This is the best way to learn *why* the code looks the way it does.
- Run `make eval-answers SET=dev`, and read 10 full answers in the report. Do you agree with every pass and fail?
- **Exercise:** pick one "partial" answer and decide whether the right fix is retrieval, the prompt, or "document it as a limit".

### Day 5: a first small change

Good first changes, all small and well contained:

- Add 3–5 new questions to `dev.toml` covering a gap you noticed (never to a held-out set), then re-run `make eval`.
- Add a test for a regex case in `safety.py` that isn't covered (look for wording the `EMERGENCY` pattern misses, like "she's choking"). Remember the classifier exists too: the regex doesn't need to catch everything, and every new pattern risks false alarms.
- Improve an error message in `main.py` that confused you this week.

Open a PR with a short description, the `make check` output, and before/after eval numbers if your change could affect them.

---

## 10. Known limits

These are known and documented; they're not surprises waiting for you. Details are in "What it can't answer" in [ARCHITECTURE.md](ARCHITECTURE.md).

- **Medicines:** no drug pages (they're licensed), so named drugs are refused or answered only at the level of a drug class.
- **Lab results:** most single results ("high ALT") aren't explained.
- **"Why do I have this symptom?":** answers are partial by design. healthdesk can list conditions, never diagnose.
- **Only 6 of 20 everyday questions get a full answer** in `realistic.toml`; 12 are partial.
- **No spelling correction:** "wat is diabeetus" can pass the floor with the wrong sources; the prompt is then the only defence.
- **Abbreviations:** "high ESR meaning" is missed; "What does the IMF do?" slips through (the corpus defines IMF as illicitly manufactured fentanyl).
- **`claude -p` isn't fully isolated:** it adds a small amount of context we can't remove without an API key (section 3.8).
- **Small eval sets:** ~30 questions per set means results are a direction, not a proof. All question sets were drafted by Claude, not taken from real users.

---

## 11. Glossary

| Term | Meaning |
|---|---|
| **Ablation** | Turning one part off to measure what it contributes, e.g. BM25-only vs hybrid |
| **Alias / also-called** | Another name for a topic ("PCOS" for Polycystic Ovary Syndrome) |
| **BM25** | The standard keyword-ranking formula; rewards rare matching words (3.4) |
| **Calibration (judge)** | Testing an LLM judge on examples with known answers before trusting it |
| **Chunk** | A passage of up to ~300 words cut from a topic summary; the unit search returns |
| **Citation id** | `[C1]`..`[C10]`: which of the 10 sent chunks a sentence came from |
| **`claude -p`** | Claude Code's command-line tool in non-interactive "print" mode; how healthdesk calls Claude |
| **Clinician** | A doctor, nurse, pharmacist or other health care provider |
| **Cosine similarity** | How close two embeddings are; higher means more similar meaning (3.5) |
| **Coverage** | The model's verdict: `full`, `partial` or `none` |
| **Crisis line / 988** | The U.S. (and Canada) Suicide & Crisis Lifeline |
| **Dev set** | A question set you may tune on; its scores are optimistic |
| **Embedding** | A list of numbers representing a text's meaning (here 384) |
| **Eval** | A measurement of the whole system on a question set |
| **Faithfulness** | Whether each claim in an answer is supported by its sources |
| **FTS5** | SQLite's built-in full-text search engine; provides BM25 |
| **Gold set** | Questions with known expected topics or outcomes |
| **Hallucination** | An AI model stating something false or made-up as fact |
| **Held-out set** | A question set never used for tuning; gives honest scores |
| **hit@k** | Whether the expected topic was in the top *k* results |
| **Hybrid search** | Combining keyword (BM25) and meaning (embedding) search |
| **Index** | `data/healthdesk.sqlite` + `data/embeddings.npz`, built by `refresh` |
| **LLM** | Large language model, such as Claude |
| **LLM-as-judge** | Using a model to grade another model's output |
| **MedlinePlus** | The U.S. National Library of Medicine's public health encyclopedia |
| **Meta sentence** | A sentence about the answer itself ("see a doctor", "the sources don't say") |
| **MRR** | Mean reciprocal rank: average of 1/rank of the first correct result |
| **NLM** | National Library of Medicine, which publishes MedlinePlus |
| **Outcome** | How an `ask` ended: answered, partial, refused_floor, refused_model, ungrounded, claude_failed |
| **Prompt** | The instructions sent to the model; ours are in `src/healthdesk/prompts/` |
| **Prompt injection** | Text in the data that tries to act as instructions to the model |
| **Provenance** | A record of exactly what produced a result (model, prompt hash, data date) |
| **Pydantic** | A Python library for typed data classes with validation |
| **RAG** | Retrieval-augmented generation: search first, then answer from what was found (3.2) |
| **Retrieval floor** | The minimum cosine below which healthdesk refuses without calling Claude (3.7) |
| **RRF** | Reciprocal rank fusion: combining rankings by summing 1/(60 + rank) (3.6) |
| **Sonnet / Haiku** | A mid-size and a small Claude model; Sonnet answers, Haiku labels safety and judges |
| **Ungrounded** | The model claimed to answer but cited no valid source; not shown to the user |
| **Wilson interval** | A confidence range for a success rate on a small sample |

---

## 12. Where to find more

| Doc | Read it for |
|---|---|
| [README.md](../README.md) | The one-screen public summary: headline numbers, diagram, top limits |
| [USAGE.md](USAGE.md), [ARCHITECTURE.md](ARCHITECTURE.md), [EVALUATION.md](EVALUATION.md) | The detail moved out of the README: commands, design decisions, every eval result |
| [docs/sample-answers.md](sample-answers.md) | Five real answers, one per outcome |
| [docs/PLAN.md](PLAN.md) | The original design, decisions log, and what changed while building (§16) |
| [docs/reviews/adversarial-review.md](reviews/adversarial-review.md) | Every bug found in review, and how each was fixed or documented |
| [docs/reviews/question-sets/](reviews/question-sets/) | The worksheets used to review each question set |
| [evals/reports/2026-12-04/](../evals/reports/2026-12-04/) | The reports behind the README numbers |
| [src/healthdesk/prompts/](../src/healthdesk/prompts/) | The three prompts: answerer, safety classifier, judge |

When you find something in this guide that's wrong or unclear, fix it in the same PR. The next person to join will thank you.
