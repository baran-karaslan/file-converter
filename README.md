# Dosya Dönüştürücü — Offline File Converter for Windows

**[English](#english) · [Türkçe](#türkçe)**

<p align="center">
  <img src="docs/screenshots/1-karanlik.png" width="270" alt="Dark theme, empty">
  <img src="docs/screenshots/2-birlestirme-aydinlik.png" width="270" alt="Light theme, merging images into one PDF">
  <img src="docs/screenshots/3-pdf-english.png" width="270" alt="English, PDF targets">
</p>

---

## English

A desktop file converter that runs **entirely offline** on Windows. Drag files onto the window, pick a target
format, choose where to save. Nothing is uploaded anywhere: unlike online converters, your invoices, photos and
documents never leave the computer. Built as a personal tool and used daily on my own PC.

### What it converts

| From | To |
|---|---|
| PDF | Word (editable text and tables), Excel (tables, numbers as real numbers), PowerPoint, JSON, JPG (one per page) |
| JSON | CSV, XML, PDF (readable report) |
| CSV, XML | JSON |
| HTML | PDF |
| JPG | PNG, WEBP, PDF, Word, ICO |
| PNG | JPG, PDF, Word, ICO |
| WEBP, HEIC (iPhone) | JPG, PDF, Word |
| ICO | JPG |

- **Batch:** convert 10 PNGs to 10 JPGs in one go; one broken file doesn't stop the others.
- **Merge:** combine several images into one PDF or Word file, one page each, in the order you set.
- **Turkish / English** interface and **dark / light** theme, remembered between launches.

### Tech stack and why

| Layer | Choice | Why |
|---|---|---|
| UI | React 19 + Vite | Many linked states (files → common targets → merge option); soft "neumorphism" design is easy in CSS |
| Window | pywebview | Uses Windows' built-in Edge WebView2, no bundled browser; JS calls Python functions directly |
| Engine | Python 3.12 | Pillow + pillow-heif, PyMuPDF, pdf2docx, python-docx, python-pptx, xlsxwriter |
| HTML → PDF | Headless Microsoft Edge | Renders modern CSS exactly like a browser; already on every Windows PC |
| Packaging | PyInstaller (one folder) + PowerShell | Runs without Python installed; ~2.5 s startup; desktop and Start menu shortcut |
| Tests | pytest | 105 tests |

### Architecture

```mermaid
flowchart LR
  UI["React UI<br/>(pywebview window)"] -->|"window.pywebview.api.convert()"| API["api.py<br/>bridge"]
  API --> C["convert.py<br/>CONVERTERS table"]
  C --> D["data.py<br/>JSON · CSV · XML"]
  C --> P["documents.py<br/>images · PDF · HTML"]
  C --> O["office.py<br/>Word · Excel · PowerPoint"]
  P --> E["Edge (headless)<br/>HTML → PDF"]
  API -. "progress events" .-> UI
```

Every conversion is one function registered under its `(source, target)` pair, so adding a format means writing
a function and adding one line to the table. The engine never imports the window library, which keeps it fully
testable without a GUI.

### Engineering highlights

- **Locale-aware numbers:** `95,5`, `1.234,56` and `1,234.56` are all read correctly; phone numbers like
  `0532…` and version strings like `1.2.3` stay text. In PDF → Excel, `7.500 TL`, `%20,00` and `$12.50` become
  real numbers that keep their original look via Excel number formats.
- **Excel-friendly CSV:** `;` separator and UTF-8 BOM so Turkish Excel opens it correctly; old Windows-1254 CSVs
  are read too. Nested JSON is flattened to dotted columns (`address.city`) and rebuilt on the way back.
- **Photos:** EXIF rotation is applied, transparency becomes white in JPG, unrotated JPGs go into PDFs without
  re-encoding (no quality loss), ICO files get every standard size up to 256 px on a square transparent canvas.
- **Safe output:** batch results never overwrite existing files (`photo (1).jpg`); half-written files are removed
  on failure; Edge runs with a throwaway profile and arguments are passed as a list (no shell injection).
- **Failure handling:** the UI shows a plain message ("file could not be read"); the real traceback goes to
  `%APPDATA%\FileConverter\hata.log`.
- **Package self-check:** `build.ps1` runs the packaged `.exe` in `--smoke` mode, converting every sample file to
  every target. If anything fails, it stops before installing. This caught DLLs that PyInstaller missed.

### Run it

Windows 10/11, Python 3.12, Node.js.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
cd ui; npm install; npm run build; cd ..
.venv\Scripts\python.exe app\main.py          # open the app
.venv\Scripts\python.exe -m pytest            # run the tests
```

`build.ps1` builds, self-checks and installs it with a desktop shortcut. It expects the Python environment at
`.venv\python.exe` (the conda layout used here); adjust the path if you use a standard venv.

### Development process

- Planned in 9 steps (`PLAN.md`), each ending with a check on real sample files and my approval before the next.
- Three design directions were mocked up side by side; "C · Soft" (neumorphism) was chosen.
- Built with Claude Code as an AI pair programmer, 27 Nov – 1 Dec 2026.
- A detailed Turkish tutorial explaining every part of the code is in [`docs/OGRETICI.md`](docs/OGRETICI.md).

### Author

**Baran Karaslan**

- GitHub: [github.com/baran-karaslan](https://github.com/baran-karaslan)
- LinkedIn: [linkedin.com/in/barankaraslan](https://www.linkedin.com/in/barankaraslan)
- Email: [baran.th.karaslan@gmail.com](mailto:baran.th.karaslan@gmail.com)

### License

[MIT](LICENSE). The screenshots use made-up sample files.

---

## Türkçe

Windows'ta **tamamen internetsiz** çalışan bir masaüstü dosya dönüştürücü. Dosyaları pencereye sürükle, hedef
formatı seç, kaydetme yerini seç. Hiçbir şey bir yere yüklenmez: çevrim içi dönüştürücülerin aksine faturaların,
fotoğrafların ve belgelerin bilgisayardan çıkmaz. Kişisel bir araç olarak yapıldı, kendi bilgisayarımda her gün
kullanıyorum.

### Neyi neye dönüştürür

| Kaynak | Hedef |
|---|---|
| PDF | Word (düzenlenebilir metin ve tablo), Excel (tablolar, sayılar gerçek sayı), PowerPoint, JSON, JPG (her sayfa ayrı) |
| JSON | CSV, XML, PDF (okunaklı rapor) |
| CSV, XML | JSON |
| HTML | PDF |
| JPG | PNG, WEBP, PDF, Word, ICO |
| PNG | JPG, PDF, Word, ICO |
| WEBP, HEIC (iPhone) | JPG, PDF, Word |
| ICO | JPG |

- **Toplu işlem:** 10 PNG'yi tek seferde 10 JPG yap; bozuk bir dosya diğerlerini durdurmaz.
- **Birleştirme:** birden çok görseli, belirlediğin sırayla her biri bir sayfa olacak şekilde tek PDF ya da Word
  dosyasında topla.
- **Türkçe / İngilizce** arayüz ve **karanlık / aydınlık** tema; seçim bir sonraki açılışta hatırlanır.

### Teknolojiler ve neden seçildiler

| Katman | Seçim | Neden |
|---|---|---|
| Arayüz | React 19 + Vite | Birbirine bağlı çok durum (dosyalar → ortak hedefler → birleştirme); yumuşak "neumorphism" tasarımı CSS'te kolay |
| Pencere | pywebview | Windows'taki Edge WebView2'yu kullanır, ayrı tarayıcı paketlenmez; JS, Python fonksiyonlarını doğrudan çağırır |
| Motor | Python 3.12 | Pillow + pillow-heif, PyMuPDF, pdf2docx, python-docx, python-pptx, xlsxwriter |
| HTML → PDF | Görünmez Microsoft Edge | Modern CSS'i tarayıcı kadar doğru çizer; her Windows'ta var |
| Paket | PyInstaller (tek klasör) + PowerShell | Python kurulu olmadan çalışır; ~2,5 sn açılış; masaüstü ve Başlat menüsü kısayolu |
| Testler | pytest | 105 test |

### Öne çıkan mühendislik kararları

- **Türkçe ve İngilizce sayılar:** `95,5`, `1.234,56` ve `1,234.56` doğru okunur; `0532…` gibi telefonlar ve
  `1.2.3` gibi sürüm numaraları metin kalır. PDF → Excel'de `7.500 TL`, `%20,00`, `$12.50` gerçek sayı olur ama
  Excel sayı biçimiyle kaynaktaki gibi görünür.
- **Excel'e uygun CSV:** `;` ayırıcı ve BOM'lu UTF-8, Türkçe Excel doğru açsın diye; eski Windows-1254 CSV'ler de
  okunur. İç içe JSON noktalı sütunlara (`adres.sehir`) düzleşir, geri dönüşte yeniden kurulur.
- **Fotoğraflar:** telefonun yön bilgisi uygulanır, saydamlık JPG'de beyaz olur, döndürülmemiş JPG PDF'e yeniden
  sıkıştırılmadan konur (kalite kaybı yok), ICO kare saydam zeminde 256 px'e kadar her standart boyutla yazılır.
- **Güvenli çıktı:** toplu işlem var olan dosyanın üzerine yazmaz (`foto (1).jpg`); hata olursa yarım dosya
  silinir; Edge tek kullanımlık profille çalışır, argümanlar liste olarak verilir (kabuk enjeksiyonu yok).
- **Hata yönetimi:** arayüz sade bir mesaj gösterir ("dosya okunamadı"); asıl sebep
  `%APPDATA%\FileConverter\hata.log` dosyasına yazılır.
- **Paket denetimi:** `build.ps1`, paketlenmiş `.exe`'yi `--smoke` modunda çalıştırıp her örnek dosyayı her
  hedefe dönüştürür; bir hata varsa kurmadan durur. PyInstaller'ın atladığı DLL'ler böyle yakalandı.

### Geliştirme süreci

- 9 adımlık bir planla (`PLAN.md`) ilerlendi; her adım gerçek örnek dosyalarla denendi, bir sonrakine onayımla geçildi.
- Üç tasarım yönü yan yana hazırlandı; "C · Yumuşak" (neumorphism) seçildi.
- Claude Code ile yapay zekâ destekli geliştirildi, 27 Kasım – 1 Aralık 2026.
- Kodun her bölümünü anlatan ayrıntılı Türkçe öğretici: [`docs/OGRETICI.md`](docs/OGRETICI.md)
  (indirilebilir: `docs/OGRETICI.pdf`).

### Lisans

[MIT](LICENSE). Ekran görüntülerinde uydurma örnek dosyalar kullanıldı.
