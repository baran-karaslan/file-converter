# Dosya Dönüştürücü (File Converter)

Sadece Baran'ın bilgisayarında çalışan, internetsiz, masaüstü simgesiyle açılan dosya dönüştürücü.
Kişisel kullanım; dağıtım yok. 9 adımlık plan tamamlandı. Kapsam ve kararlar: `PLAN.md`.

## Teknoloji
- Arayüz: React + Vite (`ui/`). Dönüşüm motoru: Python (`app/`). Pencere: pywebview.
- Paket: PyInstaller, tek klasör, `%LOCALAPPDATA%\Programs\FileConverter`. Ayarlar `%APPDATA%\FileConverter`.

## Komutlar
- Test: `.venv\python.exe -m pytest` (testler `tests/`, `pythonpath = app`)
- Derle + denetle + kur: `powershell -ExecutionPolicy Bypass -File build.ps1`
  (örnek setin tamamını paketlenmiş .exe ile dönüştürür; hata varsa kurmaz)
- Hata kaydı: `%APPDATA%\FileConverter\hata.log`

## Kurallar
- Uygulamaya başlamadan önce Baran'ın onayını al.
- Görsel seçeneklerde önizlemeleri yan yana göster, Baran seçsin.
- Tasarım "C · Yumuşak" (neumorphism): karanlık tema turuncu, aydınlık tema vişne çürüğü.
- Tüm arayüz metinleri iki dilli (TR/EN).
- Uçtan uca kontrol: gerçek pywebview penceresini scratchpad'deki bir betikle sür, sadece yerel dosya diyaloglarını taklit et.

## GitHub
- Herkese açık repo (MIT, `main`): https://github.com/baran-karaslan/file-converter
- Portfolyo kaydı: `C:\claude_project\kariyer\KARIYER.md`.

## Öğretici
- `docs/OGRETICI.md`; HTML ve PDF: `.venv\python.exe -I docs\ogretici_html.py`. Her özellikten sonra güncellenir.
