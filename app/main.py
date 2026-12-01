"""Dosya Dönüştürücü: masaüstü penceresini açar.

Kullanım:
    python app/main.py         -> derlenmiş arayüzü (ui/dist) açar
    python app/main.py --dev   -> Vite geliştirme sunucusunu (localhost:5173) açar
    python app/main.py --smoke <örnek klasörü> <çıktı klasörü>
                               -> pencere açmadan örnekleri dönüştürür (paket denetimi)
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)  # PyInstaller paketi içinde mi çalışıyor
if FROZEN:
    # Paketlenmiş uygulamada konsol yok: çıktılar ve hatalar dosyaya yazılır.
    LOG_PATH = Path(os.environ.get("APPDATA", Path.home())) / "FileConverter" / "hata.log"
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Kayıtlar eklenerek tutulur (önceki açılıştaki hata da okunabilsin); 1 MB'ı geçince sıfırlanır.
    mode = "w" if LOG_PATH.exists() and LOG_PATH.stat().st_size > 1_000_000 else "a"
    sys.stdout = sys.stderr = open(LOG_PATH, mode, encoding="utf-8", buffering=1)
    print(f"\n===== {datetime.now():%Y-%m-%d %H:%M:%S} açılış =====")

import webview
from webview.dom import DOMEventHandler

from api import Api, describe_files

# Pakette dosyalar PyInstaller'ın açtığı klasörde (_internal) durur.
ROOT = Path(sys._MEIPASS) if FROZEN else Path(__file__).resolve().parent.parent
DIST_INDEX = ROOT / "ui" / "dist" / "index.html"
DEV_URL = "http://localhost:5173"


def send_files(window, paths):
    """Dosyaları işleyip arayüze 'pywebview-files' olayıyla gönderir."""
    detail = json.dumps(describe_files(paths))
    window.evaluate_js(f"window.dispatchEvent(new CustomEvent('pywebview-files', {{ detail: {detail} }}))")


def watch_drops(window):
    """Bırakılan dosyaların tam yolları sadece Python'daki drop dinleyicisine gelir."""

    def on_drop(event):
        files = event["dataTransfer"].get("files", [])
        send_files(window, [f["pywebviewFullPath"] for f in files if f.get("pywebviewFullPath")])

    window.dom.document.events.drop += DOMEventHandler(on_drop, prevent_default=True, stop_propagation=True)


def main():
    if "--smoke" in sys.argv:
        from smoke import run

        index = sys.argv.index("--smoke")
        sys.exit(run(Path(sys.argv[index + 1]), Path(sys.argv[index + 2])))

    dev = "--dev" in sys.argv
    if not dev and not DIST_INDEX.exists():
        sys.exit("ui/dist bulunamadı. Önce 'ui' klasöründe 'npm run build' çalıştırın.")

    api = Api()
    window = webview.create_window(
        "Dosya Dönüştürücü",
        DEV_URL if dev else str(DIST_INDEX),
        js_api=api,
        width=680,
        height=720,
        min_size=(640, 560),
    )
    api._window = window
    window.events.loaded += lambda: watch_drops(window)
    webview.start(debug=dev)


if __name__ == "__main__":
    main()
