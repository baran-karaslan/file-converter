"""Arayüzün (JavaScript) çağırdığı Python fonksiyonları."""

from pathlib import Path

import webview

import settings
from convert import convert_files
from formats import TARGETS, common_targets, detect_format

OPEN_FILTER = "Desteklenen dosyalar (" + ";".join(
    f"*.{ext}" for ext in [*TARGETS, "jpeg", "htm"]
) + ")"


def describe_files(paths):
    """Yolları desteklenen dosyalar ve reddedilenler (sadece adlar) olarak ayırır."""
    files, rejected = [], []
    for raw in paths:
        path = Path(raw)
        fmt = detect_format(path)
        if fmt and path.is_file():
            files.append({"path": str(path), "name": path.name, "format": fmt, "size": path.stat().st_size})
        else:
            rejected.append(path.name)
    return {"files": files, "rejected": rejected}


class Api:
    # Alt çizgili özellikler arayüze açılmaz.
    _window = None

    def get_settings(self):
        return settings.load_settings(settings.SETTINGS_PATH)

    def save_settings(self, data):
        settings.save_settings(settings.SETTINGS_PATH, data)

    def pick_files(self):
        paths = self._window.create_file_dialog(
            webview.FileDialog.OPEN, allow_multiple=True, file_types=(OPEN_FILTER,)
        )
        return describe_files(paths or [])

    def get_targets(self, formats):
        return common_targets(formats)

    def convert(self, files, target, place, merge=False):
        return convert_files(files, target, place, merge, self._send_progress)

    def _send_progress(self, done, total):
        """İlerlemeyi arayüze bildirir (butondaki 3/10 sayacı)."""
        if self._window is not None:
            self._window.evaluate_js(
                f"window.dispatchEvent(new CustomEvent('pywebview-progress', {{ detail: {{ done: {done}, total: {total} }} }}))"
            )

    def choose_save_location(self, file_names, target, merge=False):
        """Tek dosyada ya da birleştirmede 'Farklı kaydet', birden çok dosyada klasör seçtirir. İptalde None.
        Birleştirmede önerilen ad ilk görselin adıdır."""
        if len(file_names) == 1 or merge:
            default = f"{Path(file_names[0]).stem}.{target}"
            # Filtre hedef uzantıya ayarlı: kullanıcı uzantıyı silerse Windows geri ekler.
            result = self._window.create_file_dialog(
                webview.FileDialog.SAVE, save_filename=default, file_types=(f"{target.upper()} (*.{target})",)
            )
        else:
            result = self._window.create_file_dialog(webview.FileDialog.FOLDER)
        if not result:
            return None
        return result if isinstance(result, str) else result[0]
