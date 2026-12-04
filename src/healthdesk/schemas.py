"""Data contracts shared by the pipeline steps."""

from datetime import date
from typing import Literal

from pydantic import BaseModel


class Link(BaseModel):
    """An external "read more" link from a topic page. Stored as a link only, never fetched."""

    title: str
    url: str
    organization: str | None = None
    categories: list[str] = []


class Topic(BaseModel):
    """One English MedlinePlus health topic, public-domain fields only (docs/PLAN.md §5.2)."""

    id: str
    title: str
    url: str
    date_created: date | None = None
    meta_desc: str = ""
    also_called: list[str] = []
    see_refs: list[str] = []
    mesh: list[str] = []
    groups: list[str] = []
    related: list[str] = []  # related topic titles
    summary_text: str  # HTML converted to text; headings kept as "## ..."
    links: list[Link] = []


class Chunk(BaseModel):
    chunk_id: str  # f"{topic_id}-{n}"
    topic_id: str
    n: int
    section: str | None
    text: str  # includes the "Topic: ..." header line
    n_words: int


class Hit(BaseModel):
    chunk_id: str
    topic_id: str
    title: str
    url: str
    section: str | None
    text: str
    bm25_rank: int | None = None
    vec_rank: int | None = None
    cosine: float | None = None
    score: float = 0.0


class Retrieval(BaseModel):
    query: str
    mode: str
    hits: list[Hit]
    best_cosine: float | None
    title_match: bool  # a topic title, strong alias or defined abbreviation appears in the question
    covered: bool  # passed the retrieval floor


class Answer(BaseModel):
    """What the answerer returns: run.ANSWER_SCHEMA, checked again here because --json-schema is a
    request to the CLI, not a guarantee (run.call_claude)."""

    coverage: Literal["full", "partial", "none"]
    answer_markdown: str
