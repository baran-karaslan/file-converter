"""File Converter: masaüstü penceresini açar.

Kullanım:
    python app/main.py         -> derlenmiş arayüzü (ui/dist) açar
    python app/main.py --dev   -> Vite geliştirme sunucusunu (localhost:5173) açar
"""

import sys
from pathlib import Path

import webview

ROOT = Path(__file__).resolve().parent.parent
DIST_INDEX = ROOT / "ui" / "dist" / "index.html"
DEV_URL = "http://localhost:5173"


class Api:
    """Arayüzün (JavaScript) çağırabildiği Python fonksiyonları."""

    def ping(self):
        return "bağlı"


def main():
    dev = "--dev" in sys.argv
    if not dev and not DIST_INDEX.exists():
        sys.exit("ui/dist bulunamadı. Önce 'ui' klasöründe 'npm run build' çalıştırın.")

    webview.create_window(
        "File Converter",
        DEV_URL if dev else str(DIST_INDEX),
        js_api=Api(),
        width=1000,
        height=720,
        min_size=(720, 560),
    )
    webview.start(debug=dev)


if __name__ == "__main__":
    main()
