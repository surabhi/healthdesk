# Docs

| Doc | What it's for |
|---|---|
| [ONBOARDING.md](ONBOARDING.md) | New-developer guide: the domain, the tech from scratch, a file-by-file code walkthrough, evals, rules and a first-week plan |
| [USAGE.md](USAGE.md) | Setup, every command, where data is stored |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How it works in detail, design decisions, reproducibility and privacy, licensing, what it can't answer, code layout |
| [EVALUATION.md](EVALUATION.md) | Every eval set and result: retrieval, answers, safety, faithfulness, and how far to trust the judge |
| [sample-answers.md](sample-answers.md) | Five unedited answers from the final eval run, one for each way an answer can end |
| [PLAN.md](PLAN.md) | The design: goals, decisions log, architecture, data and licensing, quality gates, risks, and what changed while building (§16) |
| [../evals/reports/2026-12-04/](../evals/reports/2026-12-04/) | The eval reports behind every number in the README and EVALUATION.md, each with a provenance table (model ids, prompt hashes, index) |

## Design review

| Review | Led to |
|---|---|
| [Adversarial review](reviews/adversarial-review.md) | Written against the finished MVP and kept as written, with a status note on each finding. 4 blocking, 10 important and 14 polish findings, all fixed or documented, plus 10 follow-ups: the retrieval floor no longer bypassed by alias matches, an advice check that could actually fail, held-out test sets, a claim-level faithfulness judge, a 911/988 line from code with a Haiku classifier, provenance stamps and index integrity checks |

## Question-set reviews

Claude drafted every question set. Before a set was used, the author marked each question on a worksheet (`ok`, `edit` or `drop`) without seeing any retriever or model output. The worksheets are kept as filled in.

| Worksheet | Set | Result |
|---|---|---|
| [dev-test-realistic.md](reviews/question-sets/dev-test-realistic.md) | `dev.toml`, `test.toml`, `realistic.toml` (98 questions) | All 57 held-out questions kept; 8 dev questions reworded |
| [abbrev.md](reviews/question-sets/abbrev.md) | `abbrev.toml` (26) | All kept. Not fully blind: 4 results were already known |
| [safety.md](reviews/question-sets/safety.md) | `safety.toml` (32) | All kept, before any run |
| [safety2.md](reviews/question-sets/safety2.md) | `safety2.toml` (32), the confirmation set | All kept, before the classifier existed |
