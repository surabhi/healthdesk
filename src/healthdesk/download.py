"""Download the newest MedlinePlus Health Topics zip."""

import re
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import IO

import httpx

from . import config

ZIP_NAME = re.compile(r"mplus_topics_compressed_(\d{4}-\d{2}-\d{2})\.zip")


# WHAT: The dates of the topic zips linked from the MedlinePlus XML page, newest first.
# WHY:  The page lists the files that exist (only the 6 most recent publication days are kept, and
#       none are published Sunday/Monday), so reading it beats guessing a date.
# WHO CALLS: candidate_dates.
def dates_from_index(html: str) -> list[str]:
    return sorted(set(ZIP_NAME.findall(html)), reverse=True)


# WHAT: Dates to try: the ones linked from the index page, or (if that page can't be read) the last
#       8 calendar days.
# WHY:  Fallback in case the page layout changes (docs/PLAN.md §15, first risk).
# WHO CALLS: fetch_latest.
def candidate_dates(client: httpx.Client, today: date | None = None) -> list[str]:
    try:
        r = client.get(config.XML_INDEX_URL)
        r.raise_for_status()
        found = dates_from_index(r.text)
        if found:
            return found
    except httpx.HTTPError:
        pass
    today = today or date.today()
    return [(today - timedelta(days=i)).isoformat() for i in range(8)]


def _valid_zip(path: Path) -> bool:
    try:
        with zipfile.ZipFile(path) as z:
            return z.testzip() is None and any(n.endswith(".xml") for n in z.namelist())
    except zipfile.BadZipFile:
        return False


# WHAT: Downloads the newest available zip into data/raw/ (reusing it if already there), checks it is
#       a valid zip with an XML file inside, and deletes all but the newest KEEP_RAW zips.
#       `client` is for tests (an httpx.MockTransport).
# WHO CALLS: main.cmd_refresh.
def fetch_latest(log=print, client: httpx.Client | None = None) -> tuple[Path, str]:
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    client = client or httpx.Client(timeout=60, follow_redirects=True, headers={"User-Agent": "healthdesk/0.1"})
    with client:
        for d in candidate_dates(client):
            dest = config.RAW_DIR / f"mplus_topics_compressed_{d}.zip"
            if dest.exists() and _valid_zip(dest):
                log(f"Using the already downloaded file for {d}.")
                _prune()
                return dest, d
            r = client.get(config.ZIP_URL.format(date=d))
            if r.status_code != 200:
                continue
            tmp = dest.with_suffix(".part")
            tmp.write_bytes(r.content)
            if not _valid_zip(tmp):
                tmp.unlink()
                continue
            tmp.rename(dest)
            log(f"Downloaded {dest.name} ({len(r.content) / 1e6:.1f} MB).")
            _prune()
            return dest, d
    raise RuntimeError("Couldn't download a MedlinePlus topics file. Check your connection and try again.")


def _prune() -> None:
    zips = sorted(config.RAW_DIR.glob("mplus_topics_compressed_*.zip"), reverse=True)
    for old in zips[config.KEEP_RAW :]:
        old.unlink()


# WHAT: The MedlinePlus data date in a topics zip's file name, e.g. "2026-12-04".
# WHY:  `refresh --file` takes any path; a wrong name used to become the index's source date and crash
#       `ask` later on date.fromisoformat (docs/reviews/adversarial-review.md O2). Raises ValueError instead.
# WHO CALLS: main.cmd_refresh.
def date_from_name(zip_path: Path) -> str:
    m = ZIP_NAME.fullmatch(zip_path.name)
    try:
        if m:
            return date.fromisoformat(m.group(1)).isoformat()
    except ValueError:
        pass
    raise ValueError(
        f"{zip_path.name!r} isn't a MedlinePlus topics file. "
        "Expected a name like mplus_topics_compressed_2026-12-04.zip."
    )


# WHAT: Opens the XML inside the zip as a binary stream (for parse.iter_topics), and closes both the
#       stream and the zip afterwards (docs/reviews/adversarial-review.md O8).
# WHO CALLS: main.cmd_refresh.
@contextmanager
def open_xml(zip_path: Path) -> Iterator[IO[bytes]]:
    try:
        z = zipfile.ZipFile(zip_path)
    except zipfile.BadZipFile:
        raise ValueError(f"{zip_path.name} isn't a valid zip file.") from None
    with z:
        name = next((n for n in z.namelist() if n.endswith(".xml")), None)
        if name is None:
            raise ValueError(f"{zip_path.name} has no XML file inside.")
        with z.open(name) as xml:
            yield xml
