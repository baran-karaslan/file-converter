import json

from settings import DEFAULTS, load_settings, save_settings


def test_missing_file_gives_defaults(tmp_path):
    assert load_settings(tmp_path / "settings.json") == DEFAULTS
    assert DEFAULTS == {"language": "tr", "theme": "dark"}


def test_saved_settings_are_loaded_back(tmp_path):
    path = tmp_path / "alt" / "settings.json"
    save_settings(path, {"language": "en", "theme": "light"})
    assert load_settings(path) == {"language": "en", "theme": "light"}


def test_invalid_values_fall_back_to_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"language": "de", "theme": "light", "extra": 1}), encoding="utf-8")
    assert load_settings(path) == {"language": "tr", "theme": "light"}


def test_corrupt_file_gives_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{bozuk", encoding="utf-8")
    assert load_settings(path) == DEFAULTS


def test_save_ignores_invalid_values(tmp_path):
    path = tmp_path / "settings.json"
    save_settings(path, {"language": "xx", "theme": "dark"})
    assert load_settings(path) == {"language": "tr", "theme": "dark"}
