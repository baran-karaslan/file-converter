"""Dil ve tema tercihlerinin kalıcı olarak saklanması.

pywebview tarayıcı depolamasını kapanışta sildiği için tercihler
%APPDATA%\\FileConverter\\settings.json dosyasında tutulur.
"""

import json
import os
from pathlib import Path

DEFAULTS = {"language": "tr", "theme": "dark"}
ALLOWED = {"language": {"tr", "en"}, "theme": {"dark", "light"}}

SETTINGS_PATH = Path(os.environ.get("APPDATA", Path.home())) / "FileConverter" / "settings.json"


def _clean(data):
    return {key: data.get(key) if data.get(key) in ALLOWED[key] else DEFAULTS[key] for key in DEFAULTS}


def load_settings(path=SETTINGS_PATH):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return dict(DEFAULTS)
    return _clean(data if isinstance(data, dict) else {})


def save_settings(path=SETTINGS_PATH, data=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(data or {}), indent=2), encoding="utf-8")
