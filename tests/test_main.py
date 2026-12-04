"""The CLI turns expected failures into one line on stderr and exit code 1 (review O1, O2)."""

import sqlite3

import httpx

from healthdesk import download, main


def test_refresh_with_a_badly_named_file(tmp_path, capsys):
    path = tmp_path / "foo.zip"
    path.write_bytes(b"")
    assert main.main(["refresh", "--file", str(path), "--no-embed"]) == 1
    err = capsys.readouterr().err
    assert "isn't a MedlinePlus topics file" in err and "Traceback" not in err


def test_network_error_is_one_line(monkeypatch, capsys):
    def offline(log=print):
        raise httpx.ConnectError("[Errno 8] nodename nor servname provided")

    monkeypatch.setattr(download, "fetch_latest", offline)
    assert main.main(["refresh", "--no-embed"]) == 1
    assert "network error (ConnectError" in capsys.readouterr().err


def test_database_error_is_one_line(monkeypatch, capsys):
    def broken(args):
        raise sqlite3.OperationalError("no such table: chunks")

    monkeypatch.setattr(main, "cmd_search", broken)
    assert main.main(["search", "gout"]) == 1
    assert "the index couldn't be read (no such table: chunks)" in capsys.readouterr().err
