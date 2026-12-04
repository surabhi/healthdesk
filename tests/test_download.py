from healthdesk.download import dates_from_index


def test_dates_from_index_newest_first():
    html = (
        'a href="xml/mplus_topics_compressed_2026-12-03.zip" x '
        "mplus_topics_compressed_2026-12-04.zip mplus_topics_2026-12-04.xml"
    )
    assert dates_from_index(html) == ["2026-12-04", "2026-12-03"]
