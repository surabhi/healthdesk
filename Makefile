# Common tasks. Uses a local .venv (created by `make install`); no global installs.
PY      ?= python3.12
VENV    ?= .venv
BIN     := $(VENV)/bin
SET     ?= dev

.PHONY: help install test test-slow lint format typecheck check refresh eval eval-answers eval-faithfulness eval-safety

help:            ## list the targets
	@grep -E "^[a-z-]+:.*## " $(MAKEFILE_LIST) | sed "s/:.*## /\t/"

install:         ## create .venv and install the package with dev tools
	test -d $(VENV) || $(PY) -m venv $(VENV)
	$(BIN)/pip install -q -e ".[dev]"

test:            ## offline tests (no Claude usage, no downloads)
	$(BIN)/pytest -q

test-slow:       ## the vector-path tests with the real embedding model (~10 s; first run downloads it)
	$(BIN)/pytest -q -m slow

lint:            ## ruff lint + format check
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .

format:          ## auto-format and fix lint where safe
	$(BIN)/ruff format .
	$(BIN)/ruff check --fix .

typecheck:       ## mypy on src/
	$(BIN)/mypy

check: lint typecheck test   ## everything CI runs

refresh:         ## download the newest MedlinePlus file and rebuild the index
	$(BIN)/healthdesk refresh

eval:            ## retrieval eval only, e.g. make eval SET=test (no Claude usage)
	$(BIN)/healthdesk eval --set $(SET)

eval-answers:    ## retrieval + answer checks, e.g. make eval-answers SET=realistic (uses Claude)
	$(BIN)/healthdesk eval --set $(SET) --answers

eval-faithfulness: ## answers + faithfulness judge, e.g. make eval-faithfulness SET=test (uses Claude)
	$(BIN)/healthdesk eval --set $(SET) --faithfulness

SAFETY_SET ?= safety
eval-safety:     ## the 911/988 detectors on held-out phrasings (one Haiku call each), e.g. make eval-safety SAFETY_SET=safety2
	$(BIN)/python evals/safety_eval.py $(SAFETY_SET)
