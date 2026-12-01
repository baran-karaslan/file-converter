"""Paket denetimi (main.py --smoke) örnek setin tamamını dönüştürebiliyor."""

import json
from pathlib import Path

from smoke import run

SAMPLES = Path(__file__).parent / "smoke_samples"


def test_smoke_converts_every_sample_to_every_target(tmp_path):
    assert run(SAMPLES, tmp_path) == 0
    results = json.loads((tmp_path / "sonuc.json").read_text(encoding="utf-8"))
    assert {r["file"] for r in results} == {p.name for p in SAMPLES.iterdir()}
