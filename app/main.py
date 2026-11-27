"""File Converter: masaüstü penceresini açar.

Kullanım:
    python app/main.py         -> derlenmiş arayüzü (ui/dist) açar
    python app/main.py --dev   -> Vite geliştirme sunucusunu (localhost:5173) açar
"""

import json
import sys
from pathlib import Path

import webview
from webview.dom import DOMEventHandler

from api import Api, describe_files

ROOT = Path(__file__).resolve().parent.parent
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
    dev = "--dev" in sys.argv
    if not dev and not DIST_INDEX.exists():
        sys.exit("ui/dist bulunamadı. Önce 'ui' klasöründe 'npm run build' çalıştırın.")

    api = Api()
    window = webview.create_window(
        "File Converter",
        DEV_URL if dev else str(DIST_INDEX),
        js_api=api,
        width=1000,
        height=720,
        min_size=(720, 560),
    )
    api._window = window
    window.events.loaded += lambda: watch_drops(window)
    webview.start(debug=dev)


if __name__ == "__main__":
    main()
