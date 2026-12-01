"""Paket denetimi: örnek klasöründeki her dosyayı gidebileceği her formata dönüştürür.

Paketlenmiş .exe'de eksik kütüphane ya da dosya varsa burada ortaya çıkar.
Sonuç <çıktı klasörü>/sonuc.json dosyasına yazılır; hepsi başarılıysa çıkış kodu 0'dır.
"""

import json

from api import describe_files
from convert import convert_files
from formats import TARGETS


def run(samples, out):
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for file in describe_files([str(p) for p in sorted(samples.iterdir()) if p.is_file()])["files"]:
        for target in TARGETS[file["format"]]:
            place = out / f"{file['name']}.{target}"
            result = convert_files([file], target, str(place))
            results.append({"file": file["name"], "target": target, "ok": not result["failed"], **result})
    (out / "sonuc.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if results and all(r["ok"] for r in results) else 1
