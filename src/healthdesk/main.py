"""healthdesk command line: refresh, search, ask, eval."""

import argparse
import sqlite3
import sys
import time

import httpx

from . import config


def cmd_refresh(args) -> int:
    from .download import date_from_name, fetch_latest, open_xml
    from .index import build
    from .parse import iter_topics

    t0 = time.time()
    if args.file:
        from pathlib import Path

        zip_path = Path(args.file)
        date = date_from_name(zip_path)
    else:
        zip_path, date = fetch_latest()
    skipped: dict = {}
    with open_xml(zip_path) as xml:
        meta = build(iter_topics(xml, skipped), source_date=date, embed=not args.no_embed, force=args.force)
    print(
        f"Index ready: {meta['topics']} topics, {meta['chunks']} chunks from MedlinePlus data of {date} "
        f"(skipped {skipped.get('no_summary', 0)} without a summary; dropped "
        f"{skipped.get('agency_lines_dropped', 0)} source-agency lines) in {time.time() - t0:.0f}s."
    )
    if skipped.get("class_p_kept"):
        # parse.py drops short <p class=""> agency lines; a long one may mean NLM changed the markup (O6).
        print(
            f'Note: kept {skipped["class_p_kept"]} long <p class=""> blocks as text. Check that they are '
            "content and not a new kind of boilerplate (see parse.py, AGENCY_LINE_MAX).",
            file=sys.stderr,
        )
    return 0


def cmd_search(args) -> int:
    from .retrieve import Retriever

    r = Retriever().search(args.question, mode=args.mode, k=args.k)
    cos = f"{r.best_cosine:.3f}" if r.best_cosine is not None else "n/a"
    print(f"mode={r.mode}  covered={r.covered}  best_cosine={cos}  title_match={r.title_match}\n")
    for i, h in enumerate(r.hits, 1):
        ranks = f"bm25#{h.bm25_rank or '-'} vec#{h.vec_rank or '-'}"
        print(f"{i}. [{h.chunk_id}] {h.title} / {h.section or '(intro)'}  ({ranks}, rrf={h.score:.4f})")
        if args.verbose:
            print("   " + h.text.replace("\n", "\n   ")[:600] + "\n")
    return 0


def cmd_ask(args) -> int:
    from .answer import ask

    result = ask(args.question, save=args.save)
    print(result.markdown)
    if result.saved_to:
        print(f"\n(saved to {result.saved_to})", file=sys.stderr)
    return 0 if result.ok else 1


def cmd_eval(args) -> int:
    if not config.EVALS_DIR.is_dir():
        raise RuntimeError("`healthdesk eval` runs from a source checkout (it needs the evals/ folder).")
    sys.path.insert(0, str(config.EVALS_DIR))
    from run_eval import run  # type: ignore[import-not-found]  # evals/run_eval.py, not part of the package

    return run(answers=args.answers, split=args.set, faithfulness=args.faithfulness, jobs=args.jobs)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="healthdesk", description="Cited health Q&A over MedlinePlus.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("refresh", help="download the newest MedlinePlus file and rebuild the index")
    r.add_argument("--file", help="use this downloaded mplus_topics_compressed_<date>.zip instead")
    r.add_argument("--no-embed", action="store_true", help="skip embeddings (BM25-only index; for debugging)")
    r.add_argument(
        "--force", action="store_true", help=f"accept a drop of more than {config.MAX_DROP:.0%} in topics or chunks"
    )
    r.set_defaults(func=cmd_refresh)

    s = sub.add_parser("search", help="show the ranked chunks for a question (no Claude call)")
    s.add_argument("question")
    s.add_argument("--mode", choices=("hybrid", "bm25", "vector"), default="hybrid")
    s.add_argument("-k", type=int, default=config.TOP_K)
    s.add_argument("-v", "--verbose", action="store_true", help="print chunk text")
    s.set_defaults(func=cmd_search)

    a = sub.add_parser("ask", help="answer a health question with MedlinePlus citations")
    a.add_argument("question")
    a.add_argument(
        "--save",
        action="store_true",
        help="also save the answer in output/ (off by default: health questions are sensitive)",
    )
    a.set_defaults(func=cmd_ask)

    e = sub.add_parser("eval", help="run the gold-set evaluation (retrieval; --answers also runs Claude)")
    e.add_argument("--answers", action="store_true", help="also generate answers (one Sonnet call per question)")
    e.add_argument(
        "--faithfulness",
        action="store_true",
        help="also judge every answer claim by claim against its sources (adds one Haiku call per answer)",
    )
    e.add_argument(
        "--set",
        choices=("dev", "test", "realistic", "abbrev"),
        default="dev",
        help="dev (tuning), test (held out), realistic (coverage of everyday questions) or abbrev "
        "(held out: abbreviations and look-alikes, review item 5); default dev",
    )
    e.add_argument(
        "--jobs",
        type=int,
        default=config.ANSWER_WORKERS,
        help=f"answers generated in parallel (default {config.ANSWER_WORKERS}; 1 = one at a time)",
    )
    e.set_defaults(func=cmd_eval)

    args = p.parse_args(argv)
    # Expected failures print one line, not a traceback (docs/reviews/adversarial-review.md O1).
    try:
        return args.func(args)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"healthdesk: {exc}", file=sys.stderr)
    except httpx.HTTPError as exc:
        print(f"healthdesk: network error ({type(exc).__name__}: {exc}). Check your connection.", file=sys.stderr)
    except sqlite3.Error as exc:
        print(f"healthdesk: the index couldn't be read ({exc}). Run `healthdesk refresh`.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
