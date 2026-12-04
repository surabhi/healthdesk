from healthdesk.parse import iter_topics, summary_to_text

from .conftest import FIXTURE


def test_english_only_and_skips_empty_summaries():
    skipped = {}
    titles = [t.title for t in iter_topics(FIXTURE, skipped)]
    assert len(titles) == 13  # 14 English topics minus Back Injuries (no summary)
    assert "Back Injuries" not in titles
    assert skipped["not_english"] == 1 and skipped["no_summary"] == 1
    assert skipped["agency_lines_dropped"] >= 1 and skipped["class_p_kept"] == 0


def test_fields(by_title):
    t = by_title["Polycystic Ovary Syndrome"]
    assert t.url == "https://medlineplus.gov/polycysticovarysyndrome.html"
    assert "PCOS" in t.also_called
    assert "Women" in t.groups
    assert "Ovarian Cysts" in t.related
    assert t.links and all(link.url.startswith("http") for link in t.links)
    assert "## What is polycystic ovary syndrome (PCOS)?" in t.summary_text


def test_summary_html_is_converted(by_title):
    text = by_title["A1C"].summary_text
    assert "<" not in text and "&lt;" not in text
    assert "- A normal A1C level is below 5.7%" in text
    assert "NIH:" not in text  # the source-agency line is dropped


def test_summary_to_text_handles_lists_and_headings():
    html = '<h3>Title</h3><p>Intro <a href="x">link</a>.</p><ul><li>One</li><li>Two</li></ul><p class="">NIH: X</p>'
    assert summary_to_text(html) == "## Title\n\nIntro link.\n\n- One\n- Two"


def test_long_class_p_blocks_are_kept_and_counted():
    # Review O6: only short agency lines are dropped; a long <p class=""> is content and is kept.
    long = "Some real content that NLM put in a classless paragraph. " * 4
    stats: dict = {}
    html = f'<p>Intro.</p><p class="">{long}</p><p class="">Centers for Disease Control and Prevention</p>'
    text = summary_to_text(html, stats)
    assert long.strip() in text and "Centers for Disease Control" not in text
    assert stats == {"agency_lines_dropped": 1, "class_p_kept": 1}
