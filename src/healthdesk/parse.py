"""MedlinePlus Health Topics XML -> Topic records."""

import re
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import IO

from .schemas import Link, Topic


# WHAT: Turns a topic's full-summary HTML into plain text: <h2-4> become "## heading", <li> becomes
#       "- item", paragraphs are separated by blank lines, links keep only their text.
# WHY:  Headings are kept because chunk.py splits on them; everything else is just readable text for the
#       index and the model. <p class=""> blocks are dropped: in this file they only hold the source
#       agency line ("NIH: National Institute of ..."), which is noise for retrieval.
class _SummaryText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0  # depth inside a dropped <p class="">

    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag == "p":
                self.skip += 1
            return
        if tag == "p" and ("class", "") in attrs:
            self.skip = 1
        elif tag in ("h2", "h3", "h4"):
            self.out.append("\n\n## ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("p", "ul", "ol", "table"):
            self.out.append("\n\n")
        elif tag in ("br", "tr"):
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if self.skip:
            if tag == "p":
                self.skip -= 1
            return
        if tag in ("h2", "h3", "h4", "p", "ul", "ol", "table"):
            self.out.append("\n\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def summary_to_text(html: str) -> str:
    p = _SummaryText()
    p.feed(html)
    p.close()
    text = "".join(p.out)
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in text.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"\n(- .*)\n\n(?=- )", r"\n\1\n", text)  # keep list items together
    return text.strip()


def _date(s: str | None):
    try:
        return datetime.strptime(s, "%m/%d/%Y").date() if s else None
    except ValueError:
        return None


def _texts(el: ET.Element, tag: str) -> list[str]:
    return [(c.text or "").strip() for c in el.findall(tag) if (c.text or "").strip()]


# WHAT: Builds a Topic from one <health-topic> element, using an allow-list of fields.
# WHY:  Only public-domain fields are read (docs/PLAN.md §5.2). External <site> entries are kept as
#       links (title, URL, organization, categories) and never fetched or indexed as text.
# WHO CALLS: iter_topics.
def topic_from_element(el: ET.Element) -> Topic:
    mesh = [(d.text or "").strip() for d in el.findall("mesh-heading/descriptor")]
    links = [
        Link(
            title=s.get("title", ""),
            url=s.get("url", ""),
            organization=(s.findtext("organization") or None),
            categories=_texts(s, "information-category"),
        )
        for s in el.findall("site")
        if s.get("url")
    ]
    return Topic(
        id=el.get("id", ""),
        title=el.get("title", ""),
        url=el.get("url", ""),
        date_created=_date(el.get("date-created")),
        meta_desc=el.get("meta-desc", ""),
        also_called=_texts(el, "also-called"),
        see_refs=_texts(el, "see-reference"),
        mesh=[m for m in mesh if m],
        groups=_texts(el, "group"),
        related=_texts(el, "related-topic"),
        summary_text=summary_to_text(el.findtext("full-summary") or ""),
        links=links,
    )


# WHAT: Streams the XML and yields English topics that have a summary; counts what it skipped.
# WHY:  iterparse + clear() keeps memory low on the ~30 MB file. Spanish is out of scope (decision
#       2026-12-04); a topic without summary text has nothing to retrieve (2 such topics on 2026-12-04).
# WHO CALLS: index.build (via main refresh) and the tests.
def iter_topics(source: str | Path | IO[bytes], skipped: dict | None = None) -> Iterator[Topic]:
    skipped = skipped if skipped is not None else {}
    for _, el in ET.iterparse(source, events=("end",)):
        if el.tag != "health-topic":
            continue
        if el.get("language") != "English":
            skipped["not_english"] = skipped.get("not_english", 0) + 1
        else:
            t = topic_from_element(el)
            if t.summary_text:
                yield t
            else:
                skipped["no_summary"] = skipped.get("no_summary", 0) + 1
        el.clear()
