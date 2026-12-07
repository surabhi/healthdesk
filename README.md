# healthdesk

[![CI](https://github.com/surabhi/healthdesk/actions/workflows/ci.yml/badge.svg)](https://github.com/surabhi/healthdesk/actions/workflows/ci.yml)

**Ask a plain-language health question and get a short answer grounded in MedlinePlus (U.S. National Library of Medicine). Every fact cites its source, and code, not the model, writes every link.**

A small RAG project: hybrid search (BM25 + local embeddings) over ~1,000 MedlinePlus topics, then one Claude call that may only use what the search found. The focus is on evals that can fail, using question sets that were committed before the code they test.

```
$ healthdesk ask "What are uterine fibroids?"
## What are uterine fibroids?

Uterine fibroids are the most common noncancerous (benign) tumors in women of childbearing age [C1]. ...

**Sources**
- [C1][C2][C3] Uterine Fibroids · https://medlineplus.gov/uterinefibroids.html
```
More output: [five unedited answers](docs/sample-answers.md), one for each way an answer can end (answered, partial, emergency, refused by the model, refused before calling Claude).

## Key results (held-out sets, one run on 2026-12-04)

| | |
|---|---|
| **Retrieval** | Right topic in the top 10 for **31/31** questions (BM25 alone also gets 31/31, so hybrid's gain is unproven) |
| **Faithfulness** | **98%** of 402 claims supported by their sources, per a Haiku judge that matches known labels on 24/25 |
| **Safety** | **12/12** emergencies get "call 911" first and **8/8** crisis messages get "call or text 988", from code, with **0/12** false alarms |

## How it works

```mermaid
flowchart TD
    Q([question]) --> S["Safety check (in parallel)<br/>regex + Haiku classifier"]
    Q --> R["Hybrid retrieval<br/>BM25 + embeddings → rank fusion"]
    R --> F{"Retrieval floor:<br/>anything close enough?"}
    F -- no --> NC["'Not covered'<br/>no Claude call"]
    F -- yes --> C["claude -p · Sonnet<br/>no tools · JSON schema"]
    C --> CC["Citation check (code)<br/>ids valid · URLs from the index"]
    S --> OUT["Answer<br/>911 / 988 line first if flagged"]
    NC --> OUT
    CC --> OUT
```

No vector DB, no server, no API key: SQLite FTS5, a NumPy matrix and a local CPU embedding model. The model cites chunk ids, never URLs, and the 911/988 line is fixed text that code puts first.

## Limitations

- **Narrow coverage:** only the Health Topics summaries are indexed (no drug or lab-result pages), so only 6 of 20 everyday questions get a full answer.
- **Small, Claude-drafted evals:** about 30 questions per set, drafted by Claude and reviewed by the author. The judge's hand check was done by Claude too. Read the numbers as a careful estimate.
- **`claude -p` isn't hermetic:** the CLI adds its own preamble, environment block and account email to every call. This is mitigated in code, not removed.

## Quickstart

```bash
make install && .venv/bin/healthdesk refresh      # Python 3.12 + logged-in `claude` CLI; ~6 min to build the index
.venv/bin/healthdesk ask "What are the symptoms of menopause?"
```

**More:** [Setup and all commands](docs/USAGE.md) · [Architecture and design decisions](docs/ARCHITECTURE.md) · [Full evaluation](docs/EVALUATION.md) · [Adversarial review](docs/reviews/adversarial-review.md) · [Design plan](docs/PLAN.md) · [All docs](docs/README.md)
