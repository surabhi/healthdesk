from healthdesk.download import dates_from_index


def test_dates_from_index_newest_first():
    html = (
        'a href="xml/mplus_topics_compressed_2026-12-03.zip" x '
        "mplus_topics_compressed_2026-12-04.zip mplus_topics_2026-12-04.xml"
    )
    assert dates_from_index(html) == ["2026-12-04", "2026-12-03"]


# ---- O2, O8: refresh --file names and the zip handle ----


def test_date_from_name_accepts_only_medlineplus_names():
    from pathlib import Path

    import pytest

    from healthdesk.download import date_from_name

    assert date_from_name(Path("/x/mplus_topics_compressed_2026-12-04.zip")) == "2026-12-04"
    for bad in ("foo.zip", "mplus_topics_compressed_2026-13-40.zip", "mplus_topics_compressed_2026-12-04.zip.part"):
        with pytest.raises(ValueError, match="isn't a MedlinePlus topics file"):
            date_from_name(Path(bad))


def test_open_xml_closes_the_zip(tmp_path):
    import zipfile

    from healthdesk.download import open_xml

    path = tmp_path / "mplus_topics_compressed_2026-12-04.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mplus_topics_2026-12-04.xml", "<health-topics/>")
    with open_xml(path) as xml:
        assert xml.read() == b"<health-topics/>"
    assert xml.closed


def test_open_xml_rejects_a_non_zip(tmp_path):
    import pytest

    from healthdesk.download import open_xml

    path = tmp_path / "mplus_topics_compressed_2026-12-04.zip"
    path.write_text("not a zip")
    with pytest.raises(ValueError, match="isn't a valid zip"), open_xml(path):
        pass
