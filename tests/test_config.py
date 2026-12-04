"""Where healthdesk keeps its data, for each kind of install (review O7)."""

from healthdesk import config


def test_healthdesk_home_wins(monkeypatch, tmp_path):
    monkeypatch.setenv("HEALTHDESK_HOME", str(tmp_path))
    assert config._root() == tmp_path


def test_source_checkout_uses_the_repo(monkeypatch):
    monkeypatch.delenv("HEALTHDESK_HOME", raising=False)
    assert config._root() == config._SOURCE_ROOT  # this test runs from the checkout


def test_installed_package_uses_a_user_folder(monkeypatch, tmp_path):
    monkeypatch.delenv("HEALTHDESK_HOME", raising=False)
    monkeypatch.setattr(config, "_SOURCE_ROOT", tmp_path / "site-packages-parent")  # no pyproject.toml there
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    assert config._root() == tmp_path / "xdg" / "healthdesk"


def test_prompts_ship_with_the_package():
    assert (config.PROMPTS_DIR / "answerer.md").read_text().strip()
    assert (config.PROMPTS_DIR / "judge.md").read_text().strip()
