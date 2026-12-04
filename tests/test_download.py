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


# ---- O12: the fallback when the XML index page can't be read ----


def _zip_bytes() -> bytes:
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("mplus_topics.xml", "<health-topics/>")
    return buf.getvalue()


def _client(index_status: int, served: dict[str, bytes]):
    import httpx

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/xml.html":
            return httpx.Response(index_status, text="<html>no links</html>")
        name = request.url.path.rsplit("/", 1)[-1]
        return httpx.Response(200, content=served[name]) if name in served else httpx.Response(404)

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_candidate_dates_fall_back_to_the_last_8_days():
    from datetime import date

    from healthdesk.download import candidate_dates

    with _client(503, {}) as c:
        got = candidate_dates(c, today=date(2026, 12, 4))
    assert got[0] == "2026-12-04" and got[-1] == "2026-11-27" and len(got) == 8


def test_fetch_latest_walks_back_to_the_newest_valid_zip(tmp_path, monkeypatch):
    from datetime import date, timedelta

    from healthdesk import config
    from healthdesk.download import fetch_latest

    monkeypatch.setattr(config, "RAW_DIR", tmp_path)
    d1, d2 = ((date.today() - timedelta(days=n)).isoformat() for n in (1, 2))
    served = {
        f"mplus_topics_compressed_{d1}.zip": b"not a zip",  # newer but broken: skipped
        f"mplus_topics_compressed_{d2}.zip": _zip_bytes(),
    }
    path, got = fetch_latest(log=lambda *_: None, client=_client(500, served))
    assert got == d2 and path == tmp_path / f"mplus_topics_compressed_{d2}.zip" and path.exists()
    assert not list(tmp_path.glob("*.part"))  # the broken download was cleaned up


def test_fetch_latest_gives_up_cleanly(tmp_path, monkeypatch):
    import pytest

    from healthdesk import config
    from healthdesk.download import fetch_latest

    monkeypatch.setattr(config, "RAW_DIR", tmp_path)
    with pytest.raises(RuntimeError, match="Couldn't download"):
        fetch_latest(log=lambda *_: None, client=_client(500, {}))
