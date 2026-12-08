# Öğretici: Dosya Dönüştürücü

> **Proje:** Dosya Dönüştürücü (File Converter): bilgisayarda internetsiz çalışan, masaüstü simgesiyle açılan
> dosya dönüştürme uygulaması.

> Bu dosya projeyi **öğrenmek** için yazıldı. Kod değiştikçe ilgili bölüm güncellenir; en sondaki
> [Değişiklik ve öğrenme günlüğü](#15-değişiklik-ve-öğrenme-günlüğü) gün gün neyin eklendiğini gösterir.
>
> **Nasıl okunur?** Bölümleri sırayla oku. Her bölümün sonunda **🧠 Kendini sına** soruları var.
> Cevaba bakmadan önce kendin cevaplamayı dene; takıldığın yerde kodu aç ve oradaki dosyayı oku.
> Diyagramlar Mermaid ile çizildi: GitHub'da ve VS Code'da ("Markdown Preview Mermaid Support" eklentisiyle)
> resim olarak görünür. İndirilebilir hâli: `docs/OGRETICI.html` ve `docs/OGRETICI.pdf`.

---

## 0. Proje bir bakışta

```mermaid
mindmap
  root(("Dosya Dönüştürücü"))
    Kullanıcı
      Sürükle bırak
      Dosya seç
      Hedef format seç
      Kaydetme yeri seç
      TR / EN
      Karanlık / Aydınlık
    Dönüşümler
      Görsel "PNG JPG WEBP HEIC ICO"
      Veri "JSON CSV XML"
      Belge "PDF Word Excel PowerPoint"
      HTML ve JSON'dan PDF
      Toplu işlem
      Görselleri tek dosyada birleştirme
    Teknik
      React + Vite "arayüz"
      Python "dönüşüm motoru"
      pywebview "pencere"
      PyInstaller "paket"
      pytest "105 test"
```

| Ölçü | Değer |
|---|---|
| Süre | 27 Kasım – 1 Aralık 2026 (9 adımlık plan) |
| Commit sayısı | 22 |
| Otomatik test | 105 (9 test dosyası, 86 test fonksiyonu; bazıları `parametrize` ile birden çok kez çalışır) |
| Desteklenen kaynak format | 10: PDF, JSON, CSV, XML, HTML, JPG, PNG, WEBP, HEIC, ICO |
| Dönüşüm çifti | 27 (`app/convert.py → CONVERTERS`) |
| Kod | Python ~1050 satır (`app/`), React/CSS ~900 satır (`ui/src/`) |
| İnternet | **Gerekmez**: her şey bilgisayarda çalışır, yazı tipleri bile uygulamaya gömülü |
| Kurulum yeri | `%LOCALAPPDATA%\Programs\FileConverter`, masaüstünde "Dosya Dönüştürücü" kısayolu |

**Tek cümleyle mimari:** Ekrandaki her şey bir **web sayfasıdır** (React), ama tarayıcıda değil, **pywebview**
penceresinde açılır; sayfa düğmeye basınca **Python fonksiyonlarını doğrudan çağırır**, dönüşümü Python yapar.
Arada bir sunucu ya da internet **yoktur**.

---

## 1. Diller ve teknolojiler

```mermaid
flowchart LR
  subgraph Pencere["🪟 pywebview penceresi (Windows'un Edge WebView2 motoru)"]
    UI["React arayüzü<br/>JSX + CSS"]
  end
  subgraph Motor["🐍 Python süreci"]
    API["api.py<br/>köprü fonksiyonları"]
    CONV["convert.py<br/>dönüşüm tablosu"]
    LIB["Pillow, PyMuPDF,<br/>python-docx, pdf2docx,<br/>python-pptx, xlsxwriter"]
  end
  EDGE["Microsoft Edge<br/>görünmez, HTML→PDF"]
  UI <-->|"window.pywebview.api.convert(...)"| API
  API --> CONV --> LIB
  CONV --> EDGE
```

| Teknoloji | Ne işe yarar | Projede nerede | Neden seçildi | Alternatifi |
|---|---|---|---|---|
| **Python 3.12** | Dönüşüm motoru, dosya işleri | `app/*.py` | Görsel, PDF, Office kütüphaneleri en zengin dil | Node.js, C# |
| **React 19** | Arayüzü bileşenlerle kurmak | `ui/src/*.jsx` | Durum (seçili dosyalar, hedef, dil) değişince ekran kendiliğinden güncellenir | Düz JS, Vue, Svelte |
| **Vite 8** | React kodunu derleyip `ui/dist` klasörüne koymak; geliştirirken anında yenileme | `ui/vite.config.js` | Hızlı, ayarı az | Webpack, Parcel |
| **pywebview 6** | Web sayfasını masaüstü penceresinde açmak, JS ↔ Python köprüsü | `app/main.py`, `app/api.py` | Windows'taki Edge motorunu kullanır: ayrı tarayıcı paketlemeye gerek yok | Electron, Tauri, PyQt |
| **Pillow + pillow-heif** | Görsel açma, dönüştürme, ICO, HEIC (iPhone fotoğrafı) | `convert.py`, `documents.py` | Python'un standart görsel kütüphanesi | OpenCV, ImageMagick |
| **PyMuPDF** | PDF okuma, sayfayı resme çevirme, tablo bulma, PDF yazma | `documents.py`, `office.py` | Hızlı, tablo bulma hazır | pypdf, pdfplumber |
| **pdf2docx** | PDF → Word, düzeni koruyarak | `office.py` | Paragraf, tablo, görseli yeniden kurar | Word'ün kendisi (kurulum ister) |
| **python-docx** | Görselleri Word dosyasına koymak | `documents.py` | Word dosyası yazmanın standart yolu | — |
| **python-pptx** | PDF → PowerPoint | `office.py` | Standart | — |
| **xlsxwriter** | PDF → Excel | `office.py` | Hücre biçimi (TL, %, binlik) yazmak kolay | openpyxl (testlerde okumak için kullanılıyor) |
| **Microsoft Edge (headless)** | HTML → PDF, JSON → PDF | `documents.py → print_to_pdf` | Windows'ta zaten kurulu; tarayıcı kadar doğru çizer | wkhtmltopdf, WeasyPrint |
| **PyInstaller** | Python + kütüphaneler + arayüzü tek klasörlük `.exe` paketine koymak | `FileConverter.spec`, `build.ps1` | Python kurulu olmadan çalışan program | Nuitka, cx_Freeze |
| **PowerShell** | Derle → denetle → kur betiği | `build.ps1` | Windows'un kendi kabuk dili | Batch (.bat) |
| **pytest** | Otomatik testler | `tests/`, `pyproject.toml` | Python'da en yaygın test aracı | unittest |
| **@fontsource, Phosphor** | Gömülü yazı tipleri (Outfit, Inter) ve ikonlar | `ui/src/main.jsx`, bileşenler | İnternetsiz çalışma şartı | Google Fonts (internet ister) |

**Projede olmayanlar:** sunucu (backend) **yok** · veritabanı **yok** · internet bağlantısı **yok** ·
TypeScript **yok** · arayüz testleri **yok** (bkz. Bölüm 10.9).

> 💡 **Bilmen gereken:** Bu proje "iki dünyalı" bir masaüstü uygulamasıdır: görünen kısım **web teknolojisi**
> (React), iş yapan kısım **Python**. Bu desene "hibrit masaüstü uygulaması" denir. VS Code, Slack, Discord da
> aynı fikirle (Electron) yapılır; biz daha hafif olan pywebview'u seçtik.

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| JSX | JavaScript XML | JavaScript içinde HTML'e benzeyen yazım: `<button>Dönüştür</button>` |
| React bileşeni | Component | Ekranın bir parçasını çizen fonksiyon (`TopBar`, `DropZone`, `FileCard`) |
| Vite | Fransızca "hızlı" | Geliştirme sunucusu + derleme aracı |
| WebView2 | — | Windows'un, programların içine gömülebilen Edge tarayıcı motoru |
| Headless | Başsız | Tarayıcının pencere açmadan, görünmeden çalışması |
| PDF | Portable Document Format | Her yerde aynı görünen belge biçimi |
| HEIC | High Efficiency Image Container | iPhone'ların varsayılan fotoğraf biçimi |
| ICO | Icon | Windows simge dosyası; içinde birden çok boyut (16, 32, 256 px) taşır |
| CSV | Comma-Separated Values | Virgülle (bizde `;`) ayrılmış tablo metni |
| XML | eXtensible Markup Language | `<ad>Ali</ad>` gibi etiketli veri biçimi |
| JSON | JavaScript Object Notation | `{"ad": "Ali"}` gibi veri biçimi |
| DOCX / XLSX / PPTX | Office Open XML | Word, Excel, PowerPoint dosyaları (içleri sıkıştırılmış XML) |
| venv | Virtual environment, sanal ortam | Projeye özel Python ve paket klasörü (`.venv`) |
| npm | Node Package Manager | JavaScript paketlerini kuran araç (`ui/package.json`) |

### ❓ Neden böyle yaptık?

- **Neden Electron değil pywebview?** Electron her programa kendi Chromium tarayıcısını koyar (~150 MB).
  pywebview, Windows'ta zaten kurulu olan Edge WebView2'yu kullanır. Ayrıca dönüşüm kütüphaneleri Python'da
  olduğu için Python ile JS'yi aynı süreçte buluşturan pywebview en kısa yoldu.
- **Neden arayüz Python'la (Tkinter, PyQt) değil de React'le?** "C · Yumuşak" tasarımı (yumuşak gölgeler,
  iki tema, gömülü yazı tipleri) CSS ile çok kolay; Tkinter'de neredeyse imkânsız. Web teknolojisi, tasarımı
  önizleyip seçmeyi de kolaylaştırdı (2. adımda tasarımlar tarayıcıda yan yana gösterildi).
- **Neden React, düz JavaScript değil?** Ekranda birbirine bağlı çok durum var: dosya listesi → ortak hedefler
  → seçili hedef → birleştirme anahtarı görünür mü → buton etkin mi. React'te bunlar `useState` ile tutulur,
  biri değişince ilgili parçalar kendiliğinden yeniden çizilir. Düz JS'de her değişiklikte ekranı elle
  güncellemek gerekirdi.
- **Neden HTML→PDF için Edge?** HTML'i doğru çizmek bir tarayıcı işidir (CSS, yazı tipleri, tablolar).
  Python'daki HTML→PDF kütüphaneleri modern CSS'in bir kısmını desteklemez. Edge her Windows'ta var, ek
  kurulum gerekmez.
- **Neden ICO, HEIC, PDF için ayrı ayrı kütüphaneler?** Tek bir "her şeyi dönüştüren" kütüphane yok. Her
  dönüşüm için o işte en iyi olan seçildi; hepsi `CONVERTERS` tablosunda tek yerde toplandı (Bölüm 3).

### 🔍 Kilit kod: her şey nereden başlıyor? (`app/main.py → main`)

```python
1  def main():
2      if "--smoke" in sys.argv:
3          from smoke import run
4          index = sys.argv.index("--smoke")
5          sys.exit(run(Path(sys.argv[index + 1]), Path(sys.argv[index + 2])))
6
7      dev = "--dev" in sys.argv
8      if not dev and not DIST_INDEX.exists():
9          sys.exit("ui/dist bulunamadı. Önce 'ui' klasöründe 'npm run build' çalıştırın.")
10
11     api = Api()
12     window = webview.create_window(
13         "Dosya Dönüştürücü",
14         DEV_URL if dev else str(DIST_INDEX),
15         js_api=api,
16         width=680, height=720, min_size=(640, 560),
17     )
18     api._window = window
19     window.events.loaded += lambda: watch_drops(window)
20     webview.start(debug=dev)
```

1. `main()` programın giriş noktası; masaüstü simgesine tıklayınca çalışan ilk fonksiyon.
2–5. `--smoke` ile açılırsa **pencere açmadan** örnek dosyaların hepsini dönüştürür ve çıkar. Paketin sağlam
   olduğunu denetlemek için (Bölüm 11).
7. `--dev`: geliştirirken Vite sunucusunu (`localhost:5173`) açar; kodu değiştirince pencere anında yenilenir.
8–9. Derlenmiş arayüz yoksa anlaşılır bir mesajla durur (sessizce boş pencere açmak yerine).
11. `Api` nesnesi: arayüzün çağırabileceği Python fonksiyonlarını taşır.
12–17. Pencere açılır. `js_api=api` **köprüyü kurar**: JavaScript'te `window.pywebview.api.convert(...)` yazınca
   Python'daki `Api.convert` çalışır.
18. `Api` de pencereyi tanısın (dosya diyaloğu açmak ve ilerleme göndermek için).
19. Sayfa yüklenince sürükle-bırak dinleyicisi takılır (Bölüm 4).
20. Pencereyi gösterir ve kapanana kadar bekler.

<details><summary>🧠 Kendini sına</summary>

1. Dönüşümü JavaScript mi yapıyor, Python mu?
2. `js_api=api` satırı silinse ne olur?
3. Uygulama neden internetsiz çalışabiliyor?

**Cevaplar:** 1) Python; JavaScript yalnızca ekranı çizer ve Python'u çağırır. 2) Arayüzde
`window.pywebview.api` oluşmaz; hiçbir düğme Python'a ulaşamaz. 3) Arayüz dosyaları (`ui/dist`), yazı tipleri
ve bütün kütüphaneler pakette; hiçbir şey internetten indirilmez.
</details>

---

## 2. Klasör yapısı

```
file_converter/
├── app/                      ← Python: dönüşüm motoru ve pencere
│   ├── main.py               ← giriş noktası: pencereyi açar, sürükle-bırakı dinler
│   ├── api.py                ← arayüzün çağırdığı fonksiyonlar (köprü)
│   ├── formats.py            ← hangi format neye dönüşür (TARGETS tablosu)
│   ├── convert.py            ← dönüşüm tablosu (CONVERTERS), görsel dönüşümleri, toplu işlem
│   ├── data.py               ← JSON ↔ CSV, JSON ↔ XML
│   ├── documents.py          ← görsel → PDF/Word, PDF → JPG/JSON, HTML/JSON → PDF
│   ├── office.py             ← PDF → Word, Excel, PowerPoint
│   ├── settings.py           ← dil ve tema tercihini saklar
│   └── smoke.py              ← paket denetimi (her örneği her hedefe dönüştürür)
├── ui/                       ← React arayüzü
│   ├── src/
│   │   ├── main.jsx          ← React'i başlatır, yazı tiplerini yükler
│   │   ├── App.jsx           ← ana bileşen: bütün durum ve olaylar burada
│   │   ├── bridge.js         ← Python köprüsü hazır olunca API'yi verir
│   │   ├── i18n.js           ← tüm metinler, TR ve EN
│   │   ├── theme.css         ← renkler (iki tema)
│   │   ├── index.css         ← yerleşim ve bileşen görünümü
│   │   └── components/       ← TopBar, DropZone, FileCard
│   ├── package.json          ← npm paketleri ve komutlar
│   └── vite.config.js
├── tests/                    ← pytest testleri
│   ├── test_*.py             ← 9 test dosyası
│   └── smoke_samples/        ← paket denetimi için 11 örnek dosya
├── assets/icon.ico, icon.svg ← uygulama simgesi
├── FileConverter.spec        ← PyInstaller tarifi
├── build.ps1                 ← derle → denetle → kur
├── requirements.txt          ← çalışma için Python paketleri (sürümleri sabit)
├── requirements-dev.txt      ← + pytest, openpyxl, pyinstaller
├── pyproject.toml            ← pytest ayarı
├── PLAN.md                   ← 9 adımlık plan ve kararlar
├── CLAUDE.md                 ← proje özeti ve kurallar
└── docs/                     ← bu öğretici
```

**Git'e girmeyenler** (`.gitignore`): `.venv/` (Python ortamı), `ornek_dosyalar/` (kişisel örnekler),
`build/` (paket çıktısı), `ui/dist`, `ui/node_modules` (`ui/.gitignore`).

```mermaid
flowchart TD
  main["main.py"] --> api["api.py"]
  main --> smoke["smoke.py"]
  smoke --> api
  smoke --> convert
  api --> settings["settings.py"]
  api --> formats["formats.py"]
  api --> convert["convert.py"]
  convert --> data["data.py"]
  convert --> documents["documents.py"]
  convert --> office["office.py"]
  office --> data
  office --> documents
```

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Modül | — | Bir `.py` dosyası; `import data` ile başka dosyadan kullanılır |
| `.gitignore` | — | Git'in görmezden geleceği dosya ve klasörlerin listesi |
| `requirements.txt` | — | `pip install -r` ile kurulacak paketler ve sürümleri |
| `.spec` | Specification | PyInstaller'a neyi nasıl paketleyeceğini anlatan Python dosyası |
| `dist` | Distribution | Derlenmiş, dağıtıma hazır çıktı klasörü |
| `node_modules` | — | npm'in indirdiği JavaScript paketleri (büyük, Git'e konmaz) |

### ❓ Neden böyle yaptık?

- **Neden `app/` ve `ui/` ayrı?** İki ayrı dil, iki ayrı araç zinciri (pip ve npm). Ayrı klasörler her birinin
  kendi ayar dosyalarıyla karışmadan yaşamasını sağlar.
- **Neden dönüşümler türe göre ayrı dosyalarda (`data`, `documents`, `office`)?** Tek bir 1000 satırlık
  `convert.py` okunmazdı. Şimdi "CSV'de bir hata var" deyince bakılacak dosya bellidir: `data.py`. Her dosya
  plandaki bir adıma denk gelir (5., 6., 8. adım).
- **Neden paket sürümleri sabit (`pillow==13.0.0`)?** Yarın kurulumu tekrarlayınca aynı sürümler gelsin; bir
  kütüphanenin yeni sürümü sessizce davranış değiştirip testleri kırmasın.
- **Neden `ornek_dosyalar/` Git'te yok ama `tests/smoke_samples/` var?** İlki kişisel, gerçek dosyalar
  (fatura vb.). İkincisi testler için özel üretilmiş, paylaşılabilir küçük örnekler.

### 🔍 Kilit kod: `pyproject.toml`

```toml
1  [tool.pytest.ini_options]
2  pythonpath = ["app"]
3  testpaths = ["tests"]
```

1. pytest'in ayar bölümü.
2. Testler `from convert import convert_files` yazabilsin diye `app/` klasörü Python'un arama yoluna eklenir.
   Bu satır olmasa testler `ModuleNotFoundError: No module named 'convert'` verirdi.
3. `pytest` yazınca yalnızca `tests/` klasöründe test arar.

<details><summary>🧠 Kendini sına</summary>

1. "PDF'ten Excel'e çevirince TL sayı olmuyor" şikâyeti gelse hangi dosyaya bakarsın?
2. `ui/dist` neden Git'te yok?
3. `office.py` hangi iki modülden fonksiyon ödünç alıyor?

**Cevaplar:** 1) `app/office.py → _cell_value`. 2) `npm run build` ile her zaman yeniden üretilebilir; üretilen
dosyalar Git'e konmaz. 3) `data.parse_number` ve `documents.clean_text`.
</details>

---

## 3. Mimari

```mermaid
flowchart TB
  subgraph UI["Arayüz katmanı · ui/src"]
    App["App.jsx<br/>durum + olaylar"]
    Comp["TopBar · DropZone · FileCard<br/>sadece çizer"]
    I18N["i18n.js<br/>metinler"]
    Bridge["bridge.js<br/>pythonApi()"]
  end
  subgraph Kopru["Köprü katmanı · app/api.py, main.py"]
    Api["Api sınıfı<br/>get_settings · save_settings · pick_files<br/>get_targets · convert · choose_save_location"]
    Drop["watch_drops<br/>sürükle-bırak"]
  end
  subgraph Motor["Motor katmanı · app/"]
    Formats["formats.py<br/>TARGETS"]
    Convert["convert.py<br/>CONVERTERS · convert_files"]
    Conv2["data.py · documents.py · office.py"]
    Set["settings.py"]
  end
  App --> Comp
  App --> I18N
  App --> Bridge --> Api
  Drop -->|"pywebview-files olayı"| App
  Api -->|"pywebview-progress olayı"| App
  Api --> Formats
  Api --> Convert --> Conv2
  Api --> Set
```

**Üç katman, üç sorumluluk:**

| Katman | Ne bilir | Ne bilmez |
|---|---|---|
| Arayüz | Ekran, dil, tema, kullanıcının tıklamaları | Dosyanın nasıl dönüştürüldüğü |
| Köprü | Pencere, dosya diyaloğu, olay gönderme | Dönüşüm ayrıntıları |
| Motor | Dosya okuma/yazma, formatlar | Pencere, ekran, dil (motor hiç `webview` içe aktarmaz) |

**Dönüşüm tablosu deseni:** Her dönüşüm `(kaynak, hedef)` çiftiyle bir fonksiyona bağlanır ve hepsinin imzası
aynıdır: `fonksiyon(kaynak_yolu, hedef_yolu, hedef_format)`. `convert_files` hangi fonksiyonun çalışacağını
`if/elif` zinciriyle değil, tablodan bakarak bulur.

```mermaid
flowchart LR
  K["('png', 'jpg')"] --> T{{"CONVERTERS"}}
  T --> F1["convert_image"]
  K2["('pdf', 'xlsx')"] --> T
  T --> F2["office.pdf_to_xlsx"]
  K3["('json', 'csv')"] --> T
  T --> F3["data.json_to_csv"]
  K4["('pdf', 'png')"] --> T
  T -.->|"yok"| F4["not_ready"]
```

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Katman | Layer | Aynı türden işleri yapan kod grubu; üst katman alttakini kullanır, tersi olmaz |
| Sorumlulukların ayrılması | Separation of concerns | Her parçanın tek bir işi olması |
| Dağıtım tablosu | Dispatch table | Anahtara göre çalışacak fonksiyonu seçen sözlük |
| Durum | State | Ekranın o anki verisi (seçili dosyalar, hedef, dil) |
| Olay | Event | "Bir şey oldu" bildirimi (`pywebview-files`, `click`) |
| Promise | Söz | "Sonuç daha sonra gelecek" nesnesi; `await` ile beklenir |
| Prop | Property | Bir React bileşenine dışarıdan verilen değer (`<TopBar theme="dark">`) |

### ❓ Neden böyle yaptık?

- **Neden motor `webview` bilmiyor?** Böylece motor penceresiz test edilebiliyor (105 testin neredeyse tamamı
  pencere açmadan çalışır) ve `--smoke` paket denetimi pencere açmadan yapılabiliyor.
- **Neden dağıtım tablosu?** Yeni dönüşüm eklemek = bir fonksiyon yazıp tabloya bir satır eklemek. 27 çift için
  `if/elif` zinciri hem uzun hem hataya açık olurdu. Tablo ayrıca "bu çift var mı?" sorusunu tek satırda
  cevaplar (`CONVERTERS.get(...)`).
- **Neden iki ayrı tablo (`TARGETS` ve `CONVERTERS`)?** `TARGETS` **planı** anlatır (arayüzde ne gösterilecek),
  `CONVERTERS` **yapılanı**. Adım adım ilerlerken planda olup henüz yazılmamış dönüşüm "henüz eklenmedi"
  (`not_ready`) olarak dürüstçe bildirildi.
- **Neden durum yalnızca `App.jsx`'te?** Bileşenler (`FileCard` vb.) sadece aldıklarını çizer ve olayı yukarı
  bildirir. Verinin tek sahibi olunca "liste iki yerde farklı" hatası olmaz. React'te buna "durumu yukarı
  taşımak" (lifting state up) denir.
- **Alternatif:** Python'da küçük bir web sunucusu (Flask) açıp arayüzü tarayıcıda göstermek. Reddedildi:
  port açmak, tarayıcı sekmesi, kapatma sorunu; pywebview köprüsü hepsinden daha basit.

### 🔍 Kilit kod: köprünün iki ucu

```js
// ui/src/bridge.js
1  let ready = null
2  export function pythonApi() {
3    ready ??= new Promise((resolve) => {
4      if (window.pywebview?.api) resolve(window.pywebview.api)
5      else window.addEventListener('pywebviewready', () => resolve(window.pywebview.api), { once: true })
6    })
7    return ready
8  }
```

1. Sözü (Promise) bir kez oluşturup saklamak için.
3. `??=`: "`ready` boşsa doldur". İkinci çağrıda aynı Promise döner.
4. Köprü hazırsa hemen ver.
5. Hazır değilse pywebview'un `pywebviewready` olayını bekle. **Neden gerekli?** React, Python köprüsü
   kurulmadan önce çalışmaya başlayabilir; doğrudan `window.pywebview.api` yazmak bazen `undefined` hatası verirdi.

```python
# app/api.py (kısaltılmış)
1  class Api:
2      _window = None   # alt çizgili özellikler arayüze açılmaz
3      def get_targets(self, formats):
4          return common_targets(formats)
5      def convert(self, files, target, place, merge=False):
6          return convert_files(files, target, place, merge, self._send_progress)
```

2. pywebview, `_` ile başlayan adları JavaScript'e göstermez; pencere nesnesi arayüzden erişilemez kalır.
3–4. JS'den `api.get_targets(['png','heic'])` çağrısı buraya gelir; Python listesi JS dizisi olarak döner.
5–6. Dönüşüm; ilerleme için `_send_progress` motora geri çağırma (callback) olarak verilir.

<details><summary>🧠 Kendini sına</summary>

1. Yeni bir dönüşüm (ör. BMP → JPG) eklemek için hangi iki tabloya dokunmak gerekir?
2. `FileCard` dosya listesini kendisi mi tutuyor?
3. Motorun `webview` içe aktarmaması neyi mümkün kılıyor?

**Cevaplar:** 1) `formats.TARGETS` (ve `ALIASES` gerekirse) ve `convert.CONVERTERS`; arayüzdeki `SUPPORTED`
listesi de güncellenmeli. 2) Hayır, `App.jsx`'ten `files` prop'u olarak alır. 3) Penceresiz test ve `--smoke`
denetimi.
</details>

---

## 4. Veri akışı

### 4.1 Dosya sürükleyip bırakma

```mermaid
sequenceDiagram
  actor K as Kullanıcı
  participant W as pywebview penceresi
  participant M as main.py watch_drops
  participant A as api.py describe_files
  participant R as App.jsx
  K->>W: Dosyaları bırakır
  W->>M: drop olayı (tam dosya yollarıyla)
  M->>A: describe_files(yollar)
  A-->>M: files ve rejected listeleri
  M->>R: evaluate_js ile pywebview-files olayı
  R->>R: addFiles: aynı yolu iki kez ekleme
  R->>A: get_targets(formatlar)
  A-->>R: ortak hedefler, ör. jpg pdf docx
  R->>K: Liste ve hedef düğmeleri görünür
```

**Önemli ayrıntı:** Tarayıcılar güvenlik için bırakılan dosyanın **tam yolunu** JavaScript'e vermez (sadece adını).
pywebview bu yolu yalnızca **Python tarafındaki** drop dinleyicisine `pywebviewFullPath` olarak verir. Bu yüzden
bırakma işini Python yakalar ve sonucu arayüze bir olayla gönderir.

### 4.2 "Dönüştür ve kaydet" düğmesi

```mermaid
sequenceDiagram
  actor K as Kullanıcı
  participant R as App.jsx convert
  participant A as Api
  participant C as convert_files
  participant F as dönüştürücü fonksiyon
  K->>R: Düğmeye basar
  R->>A: choose_save_location(adlar, hedef, birleştir)
  A->>K: Farklı Kaydet ya da Klasör seç diyaloğu
  K-->>A: Yer seçer (iptal → None)
  A-->>R: place
  R->>A: convert(files, target, place, merge)
  A->>C: convert_files(..., on_progress)
  loop Her dosya
    C->>F: CONVERTERS[(kaynak, hedef)](src, dst, target)
    F-->>C: yazılan dosyalar ya da hata
    C->>R: pywebview-progress (3/10)
  end
  C-->>R: done ve failed listeleri
  R->>K: "3 dosya kaydedildi: ..." mesajı, başarılılar listeden çıkar
```

### 4.3 Dil ve tema tercihi

```mermaid
flowchart LR
  A["Açılış"] --> B["api.get_settings()"] --> C["settings.json oku<br/>%APPDATA%\\FileConverter"]
  C -->|"yok ya da bozuk"| D["Varsayılan: tr, dark"]
  C --> E["React: settings durumu"]
  D --> E
  E --> F["html data-theme ve lang"]
  G["TR/EN ya da güneş/ay düğmesi"] --> H["updateSettings"] --> E
  H --> I["api.save_settings()"] --> C
```

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Sıralı diyagram | Sequence diagram | Kimin kime hangi sırayla mesaj gönderdiğini gösteren çizim |
| `evaluate_js` | — | Python'dan pencerede JavaScript çalıştırmak |
| `CustomEvent` | — | Kendi adımızı verdiğimiz tarayıcı olayı (`pywebview-files`) |
| Geri çağırma | Callback | Bir fonksiyona "işin bitince bunu çağır" diye verilen başka fonksiyon (`on_progress`) |
| `%APPDATA%` | Application Data | Windows'ta kullanıcıya özel program ayarları klasörü |
| Varsayılan | Default | Kayıt yoksa kullanılan değer |

### ❓ Neden böyle yaptık?

- **Neden tercihler tarayıcı depolamasında (`localStorage`) değil de dosyada?** pywebview, pencere kapanınca
  tarayıcı depolamasını siliyor (`settings.py`'nin açıklamasında yazıyor). Dosya kalıcı.
- **Neden `%APPDATA%` ve kurulum klasörü ayrı?** `build.ps1` her kurulumda kurulum klasörünü baştan kopyalar
  (`robocopy /MIR`). Tercihler orada olsaydı her güncellemede silinirdi.
- **Neden başarılı dosyalar listeden çıkıyor, başarısızlar kalıyor?** Kullanıcı başarısız olanı tekrar
  deneyebilsin, başarılıyı yanlışlıkla iki kez dönüştürmesin (29 Kasım düzeltmesi).
- **Neden önce kaydetme yeri, sonra dönüşüm?** Kullanıcı diyaloğu iptal ederse hiç iş yapılmaz; boşuna
  dönüştürülüp atılan dosya olmaz.

### 🔍 Kilit kod: `app/main.py → send_files`, `watch_drops`

```python
1  def send_files(window, paths):
2      detail = json.dumps(describe_files(paths))
3      window.evaluate_js(f"window.dispatchEvent(new CustomEvent('pywebview-files', {{ detail: {detail} }}))")
4
5  def watch_drops(window):
6      def on_drop(event):
7          files = event["dataTransfer"].get("files", [])
8          send_files(window, [f["pywebviewFullPath"] for f in files if f.get("pywebviewFullPath")])
9      window.dom.document.events.drop += DOMEventHandler(on_drop, prevent_default=True, stop_propagation=True)
```

2. Dosyalar ayıklanır, sonuç JSON metnine çevrilir. JSON aynı zamanda geçerli bir JavaScript değeridir.
3. Pencerede çalışacak JS metni üretilir. f-string içinde `{{` ve `}}` **gerçek süslü parantez** demektir.
7. pywebview'un verdiği olay sözlüğünden dosyalar.
8. Yalnızca tam yolu olanlar (klasör ya da internet bağlantısı sürüklenirse yol gelmez).
9. Belgeye drop dinleyicisi takılır. `prevent_default=True`: tarayıcı dosyayı **açmaya** çalışmasın.
   `stop_propagation=True`: olay başka dinleyicilere geçmesin (bu yüzden `App.jsx` drop'u "yakalama aşamasında"
   dinliyor, Bölüm 6.10).

<details><summary>🧠 Kendini sına</summary>

1. Bırakılan dosyanın tam yolunu neden JavaScript değil Python alıyor?
2. Kaydetme diyaloğunda "İptal"e basılırsa `convert` çağrılır mı?
3. Tema tercihi hangi dosyada, hangi klasörde saklanır?

**Cevaplar:** 1) Tarayıcı güvenliği tam yolu JS'den gizler; pywebview onu sadece Python'a verir.
2) Hayır: `choose_save_location` `None` döner, `if (!place) return`. 3) `%APPDATA%\FileConverter\settings.json`.
</details>

---

## 5. Fonksiyonlar arası çağrı ilişkileri

### 5.1 Arayüz (React)

```mermaid
flowchart TD
  main["main.jsx<br/>createRoot().render"] --> App
  App --> TopBar
  App --> DropZone
  App --> FileCard
  App -->|"useEffect açılış"| gs["api.get_settings"]
  App -->|"useEffect files değişince"| gt["api.get_targets"]
  TopBar -->|"onLanguage / onTheme"| upd["updateSettings"] --> ss["api.save_settings"]
  DropZone -->|onBrowse| browse["browse"] --> pf["api.pick_files"] --> add["addFiles"]
  ev["pywebview-files olayı"] --> add
  FileCard -->|onRemove| rm["removeFile"]
  FileCard -->|onMove| mv["moveFile"]
  FileCard -->|onRemoveAll| cl["clearFiles"]
  FileCard -->|"onTarget / onMerge"| st["setTarget / setMerge"]
  btn["Dönüştür düğmesi"] --> conv["convert"]
  conv --> csl["api.choose_save_location"]
  conv --> ac["api.convert"]
  prog["pywebview-progress olayı"] --> sp["setProgress"]
  conv --> msg["messageText → t.converted / t.failed"]
```

### 5.2 Motor (Python)

```mermaid
flowchart TD
  convert["Api.convert"] --> cf["convert_files"]
  cf -->|"merge=True"| mf["_merge_files"]
  cf -->|"her dosya"| co["_convert_one"]
  co --> op["output_path"]
  co --> up["unique_path"]
  co --> tbl{{"CONVERTERS"}}
  tbl --> ci["convert_image"]
  tbl --> ico["convert_to_ico"]
  tbl --> dj["data.json_to_csv / csv_to_json<br/>json_to_xml / xml_to_json"]
  tbl --> pj["documents.pdf_to_jpg"] --> pp["_page_path"] --> up
  tbl --> pjs["documents.pdf_to_json"] --> ct["clean_text"]
  tbl --> h["documents.html_to_pdf"] --> a4["_with_a4_default"]
  h --> ptp["print_to_pdf"] --> fe["find_edge"]
  tbl --> jp["documents.json_to_pdf"] --> rnd["_render"]
  jp --> ptp
  tbl --> sg["image_to_pdf / image_to_docx<br/>(_single)"]
  sg --> itp["images_to_pdf / images_to_docx"]
  mf --> itp
  itp --> cp["_collect_pages"] --> pi["_page_image"]
  itp --> a4for["_a4_for"]
  tbl --> ox["office.pdf_to_xlsx"] --> cv["_cell_value"] --> pn["data.parse_number"]
  cv --> nf["_number_format"]
  ox --> wr["_write_rows"]
  tbl --> od["office.pdf_to_docx"]
  tbl --> opp["office.pdf_to_pptx"]
```

### 5.3 Veri dönüşümleri (`data.py`)

```mermaid
flowchart LR
  j2c["json_to_csv"] --> rj["read_json"]
  j2c --> rows["_rows"]
  j2c --> fl["_flatten"] --> cs["_csv_scalar"] --> fs["format_scalar"]
  c2j["csv_to_json"] --> rt["_read_text"]
  c2j --> dl["_delimiter"]
  c2j --> uf["_unflatten"] --> ps["parse_scalar"] --> pn["parse_number"]
  uf --> li["_listify"]
  c2j --> wj["write_json"]
  j2x["json_to_xml"] --> rj
  j2x --> xn["_xml_name"]
  j2x --> bd["_build"] --> xn
  bd --> fs
  x2j["xml_to_json"] --> pa["_parse"] --> ps
  x2j --> wj
```

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| `useState` | React kancası (hook) | Bileşene hatırlanan bir değer ekler; değişince ekran yeniden çizilir |
| `useEffect` | React kancası | "Şu değer değişince şunu yap" (ör. dosyalar değişince hedefleri sor) |
| `useCallback` | React kancası | Fonksiyonu yeniden oluşturmadan saklar; `useEffect` bağımlılığında gereksiz tekrarı önler |
| `useRef` | React kancası | Değişince ekranı yeniden çizdirmeyen kutu (`dragDepth` sayacı) |
| Fabrika fonksiyonu | Factory | Fonksiyon üreten fonksiyon (`_single`) |
| Özyineleme | Recursion | Fonksiyonun kendini çağırması (`_flatten`, `_build`, `_parse`, `_render`) |

### ❓ Neden böyle yaptık?

- **Neden `image_to_pdf` ayrı yazılmadı da `_single(images_to_pdf)` ile üretildi?** Tek görsel, "bir görselli
  birleştirme"dir. Aynı kodu iki kez yazmak yerine birleştirme fonksiyonu sarıldı. Bir hata düzeltilince iki
  yerde birden düzelir.
- **Neden `_page_path` içinde `from convert import unique_path`?** `convert.py` zaten `documents.py`'yi içe
  aktarıyor. `documents.py` de en üstte `convert`'ü içe aktarsaydı **döngüsel içe aktarma** olurdu (A, B'yi;
  B, A'yı bekler). Fonksiyon içinde içe aktarmak, ancak çağrıldığında yükler; o anda iki modül de hazırdır.
- **Neden `office.py`, `data.parse_number`'ı kullanıyor?** Sayı okuma kuralı (95,5 ve 1.234,56) tek yerde
  yazılı; CSV ve Excel aynı kurala uyar. Kural değişirse tek yer değişir.

### 🔍 Kilit kod: `app/convert.py → _convert_one`

```python
1  def _convert_one(file, target, place, single, done, failed):
2      converter = CONVERTERS.get((file["format"], target))
3      if converter is None:
4          failed.append(_failure(file, "not_ready"))
5          return
6      dst = output_path(file["path"], target, place, single)
7      if not single:
8          dst = unique_path(dst)
9      try:
10         written = converter(file["path"], dst, target) or [dst]
11     except Exception as exc:
12         print(f"Dönüştürülemedi: {file['name']} -> {target}", file=sys.stderr)
13         traceback.print_exc()
14         dst.unlink(missing_ok=True)
15         failed.append(_failure(file, "error", str(exc)))
16         return
17     done.extend(path.name for path in written)
```

2. Tablodan fonksiyonu bul; yoksa `None`.
3–5. Çift yoksa "henüz eklenmedi" diye kaydet ve bu dosyayı bırak.
6. Çıktı yolu: tek dosyada kullanıcının seçtiği ad, çok dosyada "klasör + kaynak adı + yeni uzantı".
7–8. Çok dosyada var olan dosyanın üzerine yazma: `foto (1).jpg` yap. Tek dosyada "Farklı Kaydet" zaten
   "üzerine yazılsın mı?" diye sordu.
10. Dönüştür. Çoğu fonksiyon bir şey döndürmez (`None`), o zaman `or [dst]` ile tek çıktı sayılır. PDF→JPG gibi
    birden çok dosya yazanlar listeyi döndürür.
11. **Her türlü** hata yakalanır: bozuk dosya bütün toplu işlemi durdurmasın.
12–13. Asıl sebep hata kaydına (pakette `hata.log`) yazılır.
14. Yarım kalmış çıktı dosyası silinir.
15. Arayüze sadece "dosya okunamadı" (`error`) gider; ayrıntı `detail` alanında.

<details><summary>🧠 Kendini sına</summary>

1. `unique_path` hangi durumda çağrılmaz, neden?
2. `pdf_to_jpg` neden bir liste döndürüyor da `convert_image` döndürmüyor?
3. `_single` neyi üretir?

**Cevaplar:** 1) Tek dosyada; "Farklı Kaydet" penceresi üzerine yazma onayını zaten aldı. 2) Çok sayfalı PDF
birden çok JPG yazar; hangi dosyaların yazıldığını bildirmesi gerekir. 3) Bir görselli birleştirmeyi çağıran,
hata olursa yükselten bir dönüşüm fonksiyonu (`image_to_pdf`, `image_to_docx`).
</details>

---

## 6. Algoritmalar

### 6.1 Ortak hedefler (`formats.py → common_targets`)

Birden çok dosya seçilince yalnızca **hepsinin** gidebileceği hedefler gösterilir: kümelerin **kesişimi**.
Sıra, ilk dosyanın listesindeki sıradır (kümeler sırasızdır, bu yüzden sonunda ilk listeye göre süzülür).
Örnek: PNG `[jpg, pdf, docx, ico]` ∩ HEIC `[jpg, pdf, docx]` = `[jpg, pdf, docx]`.

### 6.2 İç içe JSON'u düzleştirme ve geri kurma (`data.py → _flatten`, `_unflatten`, `_listify`)

```mermaid
flowchart LR
  A["{ad: Ali,<br/>adres: {sehir: İzmir},<br/>etiketler: [a, b]}"] -->|"_flatten"| B["ad = Ali<br/>adres.sehir = İzmir<br/>etiketler.0 = a<br/>etiketler.1 = b"]
  B -->|"_unflatten"| C["{ad, adres: {sehir},<br/>etiketler: {0: a, 1: b}}"]
  C -->|"_listify"| D["etiketler: [a, b]"]
```

- `_flatten` **özyinelemelidir**: değer sözlükse her anahtar için, listeyse her sıra için kendini çağırır ve
  yolu noktayla uzatır.
- Geri dönerken `adres.sehir` noktadan bölünür, iç içe sözlük kurulur. Anahtarları tam olarak `0, 1, 2…` olan
  sözlükler `_listify` ile listeye çevrilir.

### 6.3 Türkçe ve İngilizce sayı okuma (`data.py → parse_number`)

| Yazılış | Kural | Sonuç |
|---|---|---|
| `25` | `INT` | 25 |
| `95.5`, `95,5` | `DECIMAL`: tek ayırıcı **her zaman ondalık** | 95.5 |
| `1.234,56` | `GROUPED_TR`: nokta binlik, virgül ondalık | 1234.56 |
| `1,234.56` | `GROUPED_EN`: virgül binlik, nokta ondalık | 1234.56 |
| `1.234.567` | `GROUPED_TR` | 1234567 |
| `05321234567` | Hiçbiri (başta sıfır) | metin kalır (telefon) |
| `1.2.3` | Hiçbiri | metin kalır (sürüm numarası) |

**Neden `1.234` tek başına 1,234 sayılıyor, 1234 değil?** Tek ayırıcı belirsizdir; kural "tek ayırıcı
ondalıktır" diye seçildi (ama Excel'deki "TL" istisnası için bkz. 6.7).

### 6.4 CSV ayırıcısını bulma (`data.py → _delimiter`)

Yalnızca **başlık satırında** `;`, sekme ve `,` sayılır; en çok olan seçilir. **Neden sadece başlık?** Veri
satırlarındaki `95,5` gibi virgüller sayımı yanıltırdı. Başlıkta hiç ayırıcı yoksa dosya tek sütundur ve `;`
kullanılır.

### 6.5 Var olan dosyanın üzerine yazmama (`convert.py → unique_path`)

`foto.jpg` varsa `foto (1).jpg`, o da varsa `foto (2).jpg`… boş ad bulunana kadar sayaç artar. Windows
Gezgini'nin kopyalarken yaptığının aynısı.

### 6.6 Görseli A4'e yerleştirme ve ICO kare zemini

- **`_a4_for`:** görsel yatay ise (genişlik > yükseklik) sayfa yatay A4 (842×595 punto), değilse dik A4.
- **PDF'te:** sayfadan 28 punto (~1 cm) kenar boşluğu bırakılan kutuya `keep_proportion=True` ile oranı
  bozulmadan sığdırılır.
- **Word'de:** ölçek = `min(kutu_genişliği / görsel_genişliği, kutu_yüksekliği / görsel_yüksekliği)`; iki
  oranın küçüğü seçilir ki görsel **iki yönde de** sığsın. Yükseklikten 20 punto pay: satır aralığı yüzünden
  görsel bir sonraki sayfaya taşmasın.
- **ICO (`convert_to_ico`):** simgeler karedir. Kenar = `max(genişlik, yükseklik)`; saydam kare bir zemin açılır,
  görsel ortalanır: `((kenar - genişlik) // 2, (kenar - yükseklik) // 2)`. Sonra 16, 24, 32, 48, 64, 128, 256
  boyutlarından **görselden büyük olmayanlar** yazılır (küçük görsel büyütülüp bulanıklaşmasın).

### 6.7 PDF tablosundaki "7.500 TL"yi gerçek sayı yapma (`office.py → _cell_value`)

```mermaid
flowchart TD
  A["Hücre metni"] --> B["Boşlukları sadeleştir<br/>clean_text"]
  B --> C{"parse_number<br/>düz sayı mı?"}
  C -->|evet| D["Sayı, biçimsiz"]
  C -->|hayır| E{"WITH_SIGN kalıbı:<br/>önde VEYA arkada<br/>% $ € £ ₺ ya da birim?"}
  E -->|"yok ya da iki yanda"| F["Metin kalır"]
  E -->|evet| G{"TL ve 7.500 gibi<br/>nokta-binlik mi?"}
  G -->|evet| H["7500 tam sayı"]
  G -->|hayır| I["parse_number(sayı kısmı)"]
  I -->|None| F
  H & I --> J["Excel biçimi üret:<br/>#,##0 &quot;TL&quot; · 0.00% · &quot;$&quot;0.00"]
  J --> K["% ise değer / 100"]
```

Sonuç: Excel'de hücre **gerçek sayı** olur (toplanabilir), ama ekranda kaynaktaki gibi "7.500 TL" görünür.

### 6.8 HTML'e A4 varsayılanını eklemek (`documents.py → _with_a4_default`)

HTML'in `<head>` etiketinin hemen arkasına `<base href="asıl klasör/">` ve `<style>@page { size: A4; }</style>`
eklenir. **Neden en başa?** CSS'te sonra gelen kural kazanır; sayfanın kendi `@page` ayarı (ör. A5) varsa o
sonra geldiği için geçerli olur. **Neden bayt düzeyinde?** Dosya metne çevrilip geri yazılsaydı
`windows-1254` ile kaydedilmiş Türkçe HTML'in harfleri bozulabilirdi. `<base>` ise kopya geçici klasörde
olsa da `logo.png` gibi göreli resimlerin asıl klasörde bulunmasını sağlar.

### 6.9 PDF sayfasını slayta sığdırma (`office.py → pdf_to_pptx`)

Slayt boyutu ilk sayfanın boyutudur. Farklı boyutlu sayfalar `scale = min(slayt_g / sayfa_g, slayt_y / sayfa_y)`
ile oranı korunarak küçültülür ve `(slayt - resim) // 2` ile ortalanır.

### 6.10 Sürükleme vurgusunun takılı kalmaması (`App.jsx → dragDepth`)

`dragenter` ve `dragleave` olayları alanın **iç öğelerine** girip çıkarken de tetiklenir. Sadece "girdi = vurgula,
çıktı = söndür" yapılsaydı vurgu yanıp sönerdi. Çözüm bir **sayaç**: her girişte +1, her çıkışta −1; sıfıra
inince söndür. Python'un drop dinleyicisi olayın yayılmasını durdurduğu için `drop` **yakalama aşamasında**
(`addEventListener('drop', drop, true)`) dinlenir ve sayaç sıfırlanır; yoksa alan sonraki sürüklemede vurgulu
kalıyordu (29 Kasım düzeltmesi).

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Küme kesişimi | Intersection | İki kümede de olan elemanlar (`&`) |
| Düzenli ifade | Regular expression, regex | Metin kalıbı: `-?(0\|[1-9]\d*)` "isteğe bağlı eksi, sonra sıfır ya da sıfırla başlamayan rakamlar" |
| `fullmatch` | — | Kalıbın metnin **tamamına** uyması (bir kısmına değil) |
| Punto | Point, pt | 1/72 inç; PDF'in uzunluk birimi. A4 = 595×842 pt |
| DPI | Dots Per Inch | İnç başına nokta; 200 DPI ile A4 sayfa ~1654×2339 piksel |
| EXIF | Exchangeable Image File Format | Fotoğrafın içindeki bilgi (yön, tarih, kamera) |
| Olay yakalama aşaması | Capture phase | Olayın hedefe inerken (yayılmadan önce) dinlenmesi |
| BOM | Byte Order Mark | Dosya başındaki `EF BB BF` baytları; Excel'e "bu UTF-8" der |

### ❓ Neden böyle yaptık?

- **Neden sayıları tahmin etmeye çalışıyoruz?** CSV'de her şey metindir. `"25"` JSON'da `"25"` (metin) kalsaydı
  kullanıcı hesap yapamazdı. Ama telefon numarası sayıya çevrilirse baştaki sıfır kaybolur. Kurallar bu iki
  hatanın arasında yol bulur ve her kural bir testle korunur (Bölüm 10).
- **Neden CSV `;` ile yazılıyor?** Türkçe Excel ondalık için virgül kullandığından liste ayırıcısı `;`'dür.
  Virgülle yazılmış CSV Türkçe Excel'de tek sütunda açılırdı.
- **Neden telefon fotoğrafının yönü düzeltiliyor (`exif_transpose`)?** Telefonlar fotoğrafı yan çekip "bunu 90°
  döndür" bilgisini EXIF'e yazar. Bilgi okunmazsa dönüştürülen dosya yan görünür.
- **Neden döndürülmemiş JPG PDF'e olduğu gibi konuyor?** JPG'yi açıp tekrar JPG olarak kaydetmek her seferinde
  kalite kaybettirir. Dönüş gerekmiyorsa orijinal baytlar kullanılır.

### 🔍 Kilit kod: `data.py → parse_number`

```python
1  INT = re.compile(r"-?(0|[1-9]\d*)")
2  DECIMAL = re.compile(r"-?(0|[1-9]\d*)[.,]\d+")
3  GROUPED_TR = re.compile(r"-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?")
4  GROUPED_EN = re.compile(r"-?[1-9]\d{0,2}(,\d{3})+(\.\d+)?")
5
6  def parse_number(text):
7      if INT.fullmatch(text):
8          return int(text)
9      if DECIMAL.fullmatch(text):
10         return float(text.replace(",", "."))
11     for pattern, thousands, decimal in ((GROUPED_TR, ".", ","), (GROUPED_EN, ",", ".")):
12         if pattern.fullmatch(text):
13             plain = text.replace(thousands, "").replace(decimal, ".")
14             return float(plain) if "." in plain else int(plain)
15     return None
```

1. `-?` isteğe bağlı eksi; `(0|[1-9]\d*)` tek başına sıfır **ya da** sıfırla başlamayan rakam dizisi. Bu yüzden
   `0532` tam sayı sayılmaz.
2. Tam kısım + tek bir `.` ya da `,` + en az bir rakam: `95.5`, `95,5`, `0,5`. `00,5` uymaz.
3. `[1-9]\d{0,2}`: 1–3 rakamlık ilk grup; `(\.\d{3})+`: bir ya da daha çok ".üç rakam"; `(,\d+)?`: isteğe bağlı
   virgüllü ondalık. `1.234,56` ve `1.234.567` uyar.
4. Aynısının İngilizcesi.
7–10. Önce basit durumlar.
11–14. Gruplu sayılarda binlik ayırıcı silinir, ondalık ayırıcı noktaya çevrilir; ondalık varsa `float`,
    yoksa `int`.
15. Hiçbiri uymadıysa sayı değildir: çağıran metin olarak bırakır.

<details><summary>🧠 Kendini sına</summary>

1. `parse_number("1.234,5")` ne döner? `parse_number("1.2.3")`?
2. `common_targets(["jpg", "png"])` ne döner?
3. 300×100 piksellik bir PNG'den ICO yapılınca zemin kaç piksel olur, hangi boyutlar yazılır?

**Cevaplar:** 1) `1234.5`; `None` (metin kalır). 2) `["pdf", "docx", "ico"]`: JPG'nin sırasıyla; `png` ve `webp`
PNG'nin listesinde yok, `jpg` de JPG'nin listesinde yok. 3) 300×300; 16, 24, 32, 48, 64, 128, 256 (hepsi ≤ 300).
</details>

---

## 7. Veritabanı

**Yok.** Uygulama kalıcı olarak yalnızca iki tercih (dil, tema) saklıyor; bunun için veritabanı gereksiz. Yerine
küçük bir JSON dosyası kullanılıyor:

```mermaid
erDiagram
  SETTINGS_JSON {
    string language "tr | en, varsayılan tr"
    string theme "dark | light, varsayılan dark"
  }
```

Konum: `%APPDATA%\FileConverter\settings.json`. Aynı klasörde hata kaydı `hata.log` da durur (Bölüm 8).

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Veritabanı | Database | Çok sayıda kaydı sorgulanabilir şekilde saklayan sistem (SQLite, Postgres) |
| Beyaz liste | Allowlist | Yalnızca izin verilen değerlerin kabul edilmesi (`ALLOWED`) |
| Kalıcılık | Persistence | Verinin program kapanınca da kalması |

### ❓ Neden böyle yaptık?

- **Neden SQLite değil?** İki alanlık veri için tablo, sorgu, şema güncellemesi gereksiz karmaşa olurdu.
  JSON dosyası okunabilir, elle düzeltilebilir.
- **Ne zaman veritabanı gerekir?** "Son 100 dönüşümün geçmişi", "sık kullanılan hedefler" gibi çok kayıtlı ve
  sorgulanan bir özellik eklenirse SQLite (Python'la birlikte gelir) doğru seçim olur.

### 🔍 Kilit kod: `settings.py → _clean`

```python
1  DEFAULTS = {"language": "tr", "theme": "dark"}
2  ALLOWED = {"language": {"tr", "en"}, "theme": {"dark", "light"}}
3  def _clean(data):
4      return {key: data.get(key) if data.get(key) in ALLOWED[key] else DEFAULTS[key] for key in DEFAULTS}
```

3–4. Sözlük üreteci (dict comprehension): her bilinen anahtar için, değer izinliyse onu, değilse varsayılanı
koy. Bilinmeyen anahtarlar (`"extra": 1`) hiç alınmaz. Hem okurken hem yazarken çalışır.

<details><summary>🧠 Kendini sına</summary>

1. `settings.json` içine `{"language": "de"}` yazılırsa uygulama hangi dille açılır?
2. Bu projeye veritabanı eklemeyi gerektirecek bir özellik örneği ver.

**Cevaplar:** 1) Türkçe; `de` izinli değil, tema da yok, ikisi de varsayılana döner. 2) Dönüşüm geçmişi.
</details>

---

## 8. Hata yönetimi

```mermaid
flowchart TD
  A["Dönüştürücü hata fırlatır"] --> B["_convert_one: except Exception"]
  B --> C["stderr: 'Dönüştürülemedi: ad -> hedef' + traceback"]
  C --> D{"Paket mi?<br/>FROZEN"}
  D -->|evet| E["%APPDATA%\\FileConverter\\hata.log<br/>(1 MB'ı geçince sıfırlanır)"]
  D -->|hayır| F["Terminal"]
  B --> G["Yarım çıktıyı sil"]
  B --> H["failed: name, reason='error', detail"]
  H --> I["Arayüz: 'Dönüştürülemedi: x.png (dosya okunamadı ya da bozuk)'"]
  B --> J["Sıradaki dosyaya devam"]
```

| Durum | Nerede ele alınıyor | Kullanıcı ne görür |
|---|---|---|
| Desteklenmeyen dosya bırakıldı | `api.describe_files → rejected` | "Desteklenmeyen dosyalar eklenmedi: not.docx" |
| Ortak hedef yok (CSV + PNG) | `common_targets → []` | "Bu dosyaların ortak bir hedef formatı yok…" |
| Tablo'da olmayan çift | `_convert_one → not_ready` | "…(bu dönüşüm henüz eklenmedi)" |
| Bozuk / okunamayan dosya | `_convert_one → except` | "…(dosya okunamadı ya da bozuk)"; diğerleri dönüşür |
| PDF→JPG yarıda kaldı | `pdf_to_jpg → except`: yazılan sayfaları siler | Hata mesajı, yarım dosya kalmaz |
| Birleştirmede bozuk görsel | `_collect_pages`: atlar, `failures`'a ekler | Diğer görsellerle PDF oluşur, bozuk olan bildirilir |
| Hiçbir görsel okunamadı | `images_to_pdf`: `if added:` | Dosya hiç yazılmaz |
| Edge yok | `print_to_pdf → RuntimeError` | "dosya okunamadı" + log'da "Microsoft Edge bulunamadı" |
| Edge PDF yazamadı | çıktı yok ya da 0 bayt → `RuntimeError` + Edge'in son 800 karakter hatası | Hata mesajı |
| Ayar dosyası bozuk | `load_settings → except (OSError, ValueError)` | Fark etmez, varsayılanlarla açılır |
| Arayüz derlenmemiş | `main → sys.exit("ui/dist bulunamadı…")` | Anlaşılır mesaj |

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| İstisna | Exception | Çalışma anında oluşan hata nesnesi; `raise` ile fırlatılır, `except` ile yakalanır |
| Traceback | Geri iz | Hatanın hangi dosyanın hangi satırında, hangi çağrı zinciriyle oluştuğunu gösteren döküm |
| stderr | Standard error | Programın hata çıktısı kanalı |
| `try / finally` | — | Hata olsa da olmasa da `finally` bloğu çalışır (`busy` durumunu kapatmak, `converter.close()`) |
| Log | Kayıt | Sonradan okumak için dosyaya yazılan olay ve hata dökümü |
| Kısmi başarısızlık | Partial failure | Toplu işlemde bazılarının başarılı, bazılarının başarısız olması |

### ❓ Neden böyle yaptık?

- **Neden `except Exception` (her hata) yakalanıyor?** Normalde geniş yakalama kötü alışkanlıktır. Burada
  sınırdayız: kullanıcının dosyası her türlü bozuk olabilir ve 7 farklı kütüphane 7 farklı hata türü fırlatır.
  Amaç "biri bozuksa diğerleri yine dönüşsün". Asıl hata kaybolmasın diye traceback log'a yazılıyor.
- **Neden kullanıcıya teknik hata gösterilmiyor?** `UnidentifiedImageError` kullanıcıya bir şey anlatmaz.
  Kullanıcı "dosya bozuk" bilgisini görür; geliştirici ayrıntıyı `hata.log`'da bulur (1 Aralık'ta eklendi).
- **Neden paket uygulamada çıktı dosyaya yönlendiriliyor?** PyInstaller'la `console=False` paketlenen programın
  konsolu yok; `print` çıktıları kaybolurdu.
- **Neden mesajlar "anahtar + değer" olarak saklanıyor?** (`{key: 'result', value: …}`) Dil değiştirilince ekrandaki
  mesaj da yeni dilde yeniden üretilebilsin.

### 🔍 Kilit kod: `main.py`'nin başı

```python
1  FROZEN = getattr(sys, "frozen", False)
2  if FROZEN:
3      LOG_PATH = Path(os.environ.get("APPDATA", Path.home())) / "FileConverter" / "hata.log"
4      LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
5      mode = "w" if LOG_PATH.exists() and LOG_PATH.stat().st_size > 1_000_000 else "a"
6      sys.stdout = sys.stderr = open(LOG_PATH, mode, encoding="utf-8", buffering=1)
7      print(f"\n===== {datetime.now():%Y-%m-%d %H:%M:%S} açılış =====")
```

1. PyInstaller paketinde `sys.frozen` vardır; normal Python'da yoktur, `getattr` varsayılan `False` döner.
3. `APPDATA` ortam değişkeni yoksa ev klasörü.
4. Klasör yoksa oluştur (`exist_ok=True`: varsa hata verme).
5. Dosya 1 MB'ı geçtiyse baştan yaz (`w`), değilse sonuna ekle (`a`). Böylece önceki açılıştaki hata da okunur
   ama dosya sonsuza dek büyümez.
6. Hem normal hem hata çıktısı dosyaya. `buffering=1`: her satır hemen yazılsın (program çökse de kayıt kalsın).
7. Her açılışa tarihli bir ayraç.

<details><summary>🧠 Kendini sına</summary>

1. 10 dosyadan 3. bozuksa kaç dosya dönüşür?
2. Kullanıcı "dönüşmedi" dedi; asıl sebebi nerede ararsın?
3. Birleştirmede bütün görseller bozuksa ne olur?

**Cevaplar:** 1) 9; bozuk olan `failed` listesinde kalır. 2) `%APPDATA%\FileConverter\hata.log`. 3) Hiç dosya
yazılmaz, hepsi `failed` olarak bildirilir.
</details>

---

## 9. Güvenlik

Uygulama internetsiz ve tek kullanıcılı olduğu için saldırı yüzeyi küçük. Yine de dikkat edilen noktalar:

```mermaid
flowchart LR
  subgraph Guvenli["✅ Alınan önlemler"]
    A["İnternet yok:<br/>veri dışarı çıkmaz"]
    B["_ ile başlayan Api<br/>özellikleri JS'ye kapalı"]
    C["subprocess liste argüman:<br/>kabuk enjeksiyonu yok"]
    D["JSON→PDF: html.escape"]
    E["Edge: ayrı geçici profil,<br/>eklentiler kapalı"]
    F["Ayarlar beyaz listeyle"]
    G["Üzerine yazmama:<br/>unique_path"]
  end
  subgraph Dikkat["⚠️ Bilinen sınır"]
    H["Güvenilmeyen HTML→PDF:<br/>sayfanın JS'i Edge'de çalışır"]
  end
```

| Önlem | Kod | Neyi önler |
|---|---|---|
| Hiçbir ağ isteği yok, yazı tipleri gömülü | `main.jsx`, `requirements.txt` | Dosyaların ya da adlarının bir yere gönderilmesi |
| `_window` alt çizgili | `api.py` | Arayüzden pencere nesnesine doğrudan erişim |
| `subprocess.run([edge, ..., uri])` liste halinde | `print_to_pdf` | Dosya adında `&`, `"` gibi karakterlerle komut enjeksiyonu |
| `html.escape` | `_render`, `_with_a4_default` | JSON'daki `<script>` metninin PDF sayfasında kod olarak çalışması |
| `--user-data-dir` geçici, `--disable-extensions` | `print_to_pdf` | Açık Edge oturumuna, çerezlere, eklentilere karışma |
| `_clean` beyaz listesi | `settings.py` | Bozuk ya da kötü niyetli ayar dosyasının arayüze tuhaf değer sokması |
| Dosya filtresi + `describe_files` | `api.py` | Desteklenmeyen dosyanın işlenmeye çalışılması |

**Bilinen sınır:** HTML→PDF dönüşümünde HTML dosyasının içindeki JavaScript, Edge'de (ayrı profilde, görünmeden)
çalışır. Kendi faturan, kendi sayfan için sorun değil; internetten gelen tanımadığın bir HTML'i dönüştürmek,
o sayfayı tarayıcıda açmakla aynı risktedir.

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Saldırı yüzeyi | Attack surface | Programın dışarıdan etkilenebilecek bütün noktaları |
| Enjeksiyon | Injection | Veri olarak verilen metnin kod/komut olarak çalıştırılması |
| XSS | Cross-Site Scripting | Sayfaya zararlı betik sokma |
| Kaçış | Escape | `<` gibi özel karakterleri `&lt;` yaparak zararsızlaştırma |
| Kabuk | Shell | Komut satırı yorumlayıcısı (cmd, PowerShell) |
| Profil | — | Tarayıcının çerez, geçmiş, eklenti klasörü |

### ❓ Neden böyle yaptık?

- **Neden `subprocess.run(liste)` ve `shell=True` değil?** Liste verildiğinde her eleman programa **tek argüman**
  olarak gider; kabuk araya girmez. Dosya adı `fatura & del *.*.html` bile olsa sadece bir ad olarak kalır.
- **Neden ayrı Edge profili?** Kullanıcının açık Edge penceresi varsa headless Edge onun profiline bağlanıp
  takılabilirdi; ayrıca çerezlere ve oturumlara hiç dokunmamak daha güvenli.
- **Neden kişisel örnek dosyalar Git'te yok?** `ornek_dosyalar/` gerçek faturalar içerebilir; depo herkese açık
  olunca kişisel veri sızmasın. Testler kendi ürettikleri sahte verilerle çalışır.

### 🔍 Kilit kod: `documents.py → print_to_pdf`

```python
1  with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
2      result = subprocess.run(
3          [edge, "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
4           "--disable-extensions", f"--user-data-dir={profile}", "--no-pdf-header-footer",
5           f"--print-to-pdf={dst}", Path(html_path).resolve().as_uri()],
6          capture_output=True, timeout=120, creationflags=subprocess.CREATE_NO_WINDOW,
7      )
8  if not dst.exists() or dst.stat().st_size == 0:
9      detail = result.stderr.decode(errors="replace").strip()[-800:]
10     raise RuntimeError(f"Edge PDF oluşturamadı (çıkış kodu {result.returncode}): {detail}")
```

1. Geçici klasör = tek kullanımlık Edge profili; blok bitince silinir.
3–5. Görünmez Edge, ilk açılış ekranı yok, eklentiler kapalı, sayfanın üst/alt bilgisi (adres, tarih) basılmaz.
   Dosya yolu `file:///C:/...` adresine çevrilir (Türkçe karakterler doğru kodlanır).
6. Çıktıyı yakala, 120 saniyede bitmezse kes, siyah konsol penceresi açma.
8–10. Başarı **sonuca bakarak** ölçülür: PDF dosyası var ve boş değil mi? Değilse Edge'in hata çıktısının son 800
   karakteri hata mesajına eklenir (log'da sebebi görmek için).

<details><summary>🧠 Kendini sına</summary>

1. JSON dosyasında `"ad": "<script>alert(1)</script>"` varsa PDF'te ne görünür?
2. `shell=True` kullanılsaydı ne riski olurdu?
3. HTML→PDF'te hangi durumda dikkatli olmalısın?

**Cevaplar:** 1) Metin olarak `<script>alert(1)</script>`; kaçışlandığı için çalışmaz. 2) Dosya adındaki özel
karakterler komut olarak yorumlanabilirdi. 3) Tanımadığın kaynaktan gelen HTML: içindeki JS Edge'de çalışır.
</details>

---

## 10. Testler

### 10.1 Neden test yazıyoruz?

Bu projede 27 dönüşüm çifti, onlarca kenar durum (Türkçe sayılar, telefon numarası, saydam PNG, yan çekilmiş
fotoğraf, windows-1254 HTML) var. Her değişiklikten sonra bunları elle denemek saatler sürer ve bir şey mutlaka
unutulur. Testler bu kontrolü **18 saniyede** yapar.

```mermaid
flowchart LR
  A["Kodu değiştir"] --> B["pytest: 105 test, ~18 sn"]
  B -->|"hepsi yeşil"| C["Güvenle commit"]
  B -->|"biri kırmızı"| D["Neyi bozduğunu hemen gör"]
  D --> A
```

Projede testin üç somut faydası oldu:
- **Gerileme yakalama:** CSV'ye Türkçe sayı biçimleri eklenirken (`1.234,56`) eski `95.5` testleri hâlâ yeşil
  kalmalıydı; bir kural ötekini bozsaydı test hemen gösterirdi.
- **Belgeleme:** `test_targets_match_the_plan` plan tablosunun ta kendisi; plan ile kod ayrışırsa kırılır.
- **Paket denetimi:** `build.ps1`, paketlenmiş `.exe`'yi aynı örneklerle dener; eksik bir DLL kurulumdan önce yakalanır.

### 10.2 Terimler sözlüğü (testlerde geçen her kelime)

| Terim | Ne demek | Projede örnek |
|---|---|---|
| **Test fonksiyonu** | Adı `test_` ile başlayan fonksiyon; pytest kendiliğinden bulur | `def test_jpeg_and_htm_are_aliases()` |
| **`assert`** | "Bu doğru olmalı"; değilse test kırılır | `assert detect_format("a.jpeg") == "jpg"` |
| **Birim testi** (unit test) | Tek fonksiyonu tek başına dener | `test_formats.py` |
| **Entegrasyon testi** | Birden çok parçayı birlikte dener (gerçek dosya yazıp okur) | `test_data.py`: `convert_files` → dosya → oku |
| **Duman testi** (smoke test) | "Her şey en azından çalışıyor mu?" kaba kontrolü | `test_smoke.py` |
| **Fixture** | pytest'in teste hazır verdiği malzeme | `tmp_path`, `capsys` |
| **`tmp_path`** | Her test için yeni, boş, geçici klasör | Her test kendi dosyalarını orada üretir |
| **`capsys`** | Testin `print`/stderr çıktısını yakalar | `test_failure_reason_is_written_to_error_output` |
| **`parametrize`** | Aynı testi farklı girdilerle çalıştırır | 11 sayı biçimi tek testte |
| **`skipif`** | Şart sağlanmazsa testi atla | `needs_edge`: Edge yoksa HTML testleri atlanır |
| **Sahte nesne** (fake / mock) | Gerçeğinin yerine geçen basit nesne | `FakeWindow`: dosya diyaloğu açmadan Api'yi dener |
| **Gidiş-dönüş testi** (round trip) | A→B→A yapınca başa dönülüyor mu? | `test_json_csv_json_round_trip` |
| **Kenar durum** (edge case) | Nadir ama hata çıkaran girdi | `05321234567`, `00,5`, saydam PNG |
| **Gerileme** (regression) | Eskiden çalışan bir şeyin bozulması | — |
| **Kırmızı / yeşil** | Başarısız / başarılı test | — |
| **TDD** | Test-Driven Development: önce test, sonra kod | Bölüm 10.8 |

### 10.3 Testler nasıl çalışıyor?

```mermaid
flowchart TD
  a["Terminalde: .venv\python.exe -m pytest"] --> b["pyproject.toml: testpaths=tests, pythonpath=app"]
  b --> c["tests/ içindeki test_*.py dosyaları bulunur"]
  c --> d["Her test_ fonksiyonu çalışır;<br/>parametrize olanlar her girdi için ayrı"]
  d --> e{"assert'ler"}
  e -->|"hepsi doğru"| f["nokta ."]
  e -->|"biri yanlış"| g["F + beklenen / gerçek değer"]
  f & g --> h["Özet: 105 passed"]
```

| Test dosyası | Neyi test eder | Test sayısı (çalışan) |
|---|---|---|
| `test_formats.py` | Uzantıdan format, hedef tablosu, ortak hedefler | 7 |
| `test_settings.py` | Tercihleri okuma/yazma, bozuk dosya | 5 |
| `test_api.py` | `describe_files`: kabul/ret | 2 |
| `test_convert.py` | Görsel dönüşümleri, ICO, çıktı adları, hatalar | 19 |
| `test_data.py` | JSON ↔ CSV ↔ XML, sayılar, kodlamalar | 34 |
| `test_documents.py` | Görsel→PDF, PDF→JPG/JSON, HTML/JSON→PDF | 15 |
| `test_merge.py` | Birleştirme, ilerleme, kaydetme diyaloğu | 13 |
| `test_office.py` | PDF→Word/Excel/PowerPoint | 9 |
| `test_smoke.py` | Örnek setin tamamı her hedefe | 1 |

**Gerçek çıktı — hepsi geçtiğinde:**
```
........................................................................ [ 68%]
.................................                                        [100%]
105 passed in 17.96s
```
Her nokta bir geçen test. `-v` eklersen (`pytest -v`) her testin adını ayrı satırda görürsün.

**Gerçek çıktı — biri kırıldığında** (deneme için bilerek yanlış beklenti yazıldı: `a.jpeg` için `"jpeg"` beklendi):
```
F                                                                        [100%]
================================== FAILURES ===================================
_______________________ test_jpeg_alias_yanlis_beklenti _______________________

    def test_jpeg_alias_yanlis_beklenti():
>       assert detect_format("a.jpeg") == "jpeg"
E       AssertionError: assert 'jpg' == 'jpeg'
E
E         - jpeg
E         ?   -
E         + jpg

...\test_ornek_hata.py:5: AssertionError
=========================== short test summary info ===========================
FAILED ::test_jpeg_alias_yanlis_beklenti - AssertionError: assert 'jpg' == 'j...
1 failed in 9.17s
```
Nasıl okunur:
- **`>` işaretli satır:** kırılan `assert`.
- **`E` satırları:** `assert 'jpg' == 'jpeg'` → solda **gelen** (`'jpg'`), sağda **beklenen** (`'jpeg'`).
- **`- jpeg` / `+ jpg`:** fark; `-` beklenen, `+` gelen. `?   -` farkın tam yerini işaretler.
- **`:5:`** dosyanın 5. satırı. Hata ayıklamaya buradan başlanır. Burada kod doğru, **test yanlış**: `jpeg`'in
  `jpg`'ye dönmesi istenen davranış. Kırmızı test her zaman "kod bozuk" demek değildir; önce beklentinin doğru
  olup olmadığını sor.

### 10.4 Kod okuma 1 — `tests/test_formats.py` (birim testi)

```python
1  from formats import TARGETS, common_targets, detect_format
2
3  def test_detects_format_from_extension_case_insensitively():
4      assert detect_format("C:/belgeler/Teklif.PDF") == "pdf"
5      assert detect_format("foto.heic") == "heic"
6
7  def test_jpeg_and_htm_are_aliases():
8      assert detect_format("a.jpeg") == "jpg"
9      assert detect_format("b.htm") == "html"
10
11 def test_unsupported_or_missing_extension_returns_none():
12     assert detect_format("rapor.docx") is None
13     assert detect_format("README") is None
...
32 def test_common_targets_of_same_format():
33     assert common_targets(["pdf", "pdf"]) == ["docx", "xlsx", "pptx", "json", "jpg"]
34
35 def test_common_targets_keep_order_of_first_format():
36     assert common_targets(["png", "heic"]) == ["jpg", "pdf", "docx"]
37
38 def test_common_targets_empty_when_nothing_shared():
39     assert common_targets(["csv", "png"]) == []
40     assert common_targets([]) == []
```

1. `pythonpath = ["app"]` sayesinde `app/formats.py` doğrudan içe aktarılır.
3. **Test adı cümle gibi:** "uzantıdan formatı büyük-küçük harf gözetmeden bulur". Kırılınca ne bozulduğu adından belli.
4. Büyük harfli `.PDF` ve tam yol: gerçekte kullanıcıdan böyle gelir.
7–9. Takma adlar: `jpeg` ve `htm` yaygın uzantılar.
11–13. **Olumsuz durum:** desteklenmeyen ve uzantısız dosya. İyi test setinde "ne olmamalı" da test edilir.
12. `is None`: `None` karşılaştırmasında `==` yerine `is` kullanılır.
36. **Sıra** test ediliyor: `["pdf", "jpg", "docx"]` dönseydi kesişim doğru ama sıra yanlış olurdu, test kırılırdı.
40. **Boş liste kenar durumu:** hiç dosya yokken çökmesin.

### 10.5 Kod okuma 2 — `tests/test_settings.py` (`tmp_path` ile dosya testi)

```python
1  def test_missing_file_gives_defaults(tmp_path):
2      assert load_settings(tmp_path / "settings.json") == DEFAULTS
3      assert DEFAULTS == {"language": "tr", "theme": "dark"}
4
5  def test_saved_settings_are_loaded_back(tmp_path):
6      path = tmp_path / "alt" / "settings.json"
7      save_settings(path, {"language": "en", "theme": "light"})
8      assert load_settings(path) == {"language": "en", "theme": "light"}
9
10 def test_invalid_values_fall_back_to_defaults(tmp_path):
11     path = tmp_path / "settings.json"
12     path.write_text(json.dumps({"language": "de", "theme": "light", "extra": 1}), encoding="utf-8")
13     assert load_settings(path) == {"language": "tr", "theme": "light"}
14
15 def test_corrupt_file_gives_defaults(tmp_path):
16     path = tmp_path / "settings.json"
17     path.write_text("{bozuk", encoding="utf-8")
18     assert load_settings(path) == DEFAULTS
```

1. Fonksiyon parametresi `tmp_path`: pytest bunu görür ve her teste **yeni, boş** bir geçici klasör verir. Testler
   gerçek `%APPDATA%` dosyana **hiç dokunmaz**.
2. Dosya yoksa varsayılan.
3. Varsayılanların kendisi de sabitlenir: biri yanlışlıkla `"en"` yaparsa test yakalar.
6. `alt` klasörü yok: `save_settings`'in klasörü kendisi oluşturduğu da böylece test edilir.
7–8. **Gidiş-dönüş:** yaz, geri oku, aynı mı?
12–13. Geçersiz dil (`de`) varsayılana döner, geçerli tema (`light`) korunur, bilinmeyen `extra` atılır.
17. Yarım JSON: `json.loads` hata fırlatır; `load_settings` yakalayıp varsayılana dönmeli.

### 10.6 Kod okuma 3 — `tests/test_convert.py` (hatalı dosya ve `capsys`)

```python
1  def test_broken_file_is_reported_and_others_continue(tmp_path):
2      bad = tmp_path / "bozuk.png"
3      bad.write_bytes(b"bu bir resim degil")
4      good = make_image(tmp_path / "iyi.png", "PNG")
5      out = tmp_path / "out"
6      out.mkdir()
7
8      result = convert_files([{"path": str(bad), "name": "bozuk.png", "format": "png"}, good], "jpg", str(out))
9
10     assert result["done"] == ["iyi.jpg"]
11     assert [f["name"] for f in result["failed"]] == ["bozuk.png"]
12     assert result["failed"][0]["reason"] == "error"
13     assert not (out / "bozuk.jpg").exists()
14
15 def test_failure_reason_is_written_to_error_output(tmp_path, capsys):
16     bad = tmp_path / "bozuk.png"
17     bad.write_bytes(b"bu bir resim degil")
18     convert_files([{"path": str(bad), "name": "bozuk.png", "format": "png"}], "jpg", str(tmp_path / "x.jpg"))
19     err = capsys.readouterr().err
20     assert "Dönüştürülemedi: bozuk.png -> jpg" in err
21     assert "UnidentifiedImageError" in err
```

3. Uzantısı `.png` ama içi metin: "bozuk dosya" böyle **taklit edilir**.
4. `make_image`: dosyanın başındaki yardımcı; Pillow ile 40×20 piksellik gerçek bir görsel üretir. Testler
   hazır dosyaya değil, kendi ürettikleri veriye dayanır.
5–6. Çok dosyalı dönüşümde hedef bir klasördür.
8. **Bozuk önce** veriliyor: bozuk dosya döngüyü durdursaydı `iyi.png` hiç dönüşmezdi; test tam bunu yakalar.
**AAA düzeni:** hazırla (2–6), çalıştır (8), doğrula (10–13). Boş satırlar bu üç bölümü ayırır.
13. Yarım dosya kalmamalı (`dst.unlink`).
15. `capsys` fixture'ı stdout/stderr'i yakalar.
19. Yakalanan hata çıktısı.
20–21. Hem kullanıcı dostu satır hem asıl sebep (Pillow'un `UnidentifiedImageError`'ı) log'a yazılmış mı? 1 Aralık'ta
    `hata.log` eklenirken bu test yazıldı.

### 10.7 Kod okuma 4 — `tests/test_merge.py` (sahte pencere)

```python
1  class FakeWindow:
2      def __init__(self):
3          self.calls = []
4      def create_file_dialog(self, kind, **options):
5          self.calls.append((kind, options))
6          return "C:/secilen"
7
8  def test_merge_asks_for_one_file_named_after_first_image():
9      api = Api()
10     api._window = FakeWindow()
11     api.choose_save_location(["tatil.jpg", "deniz.png"], "pdf", True)
12     kind, options = api._window.calls[0]
13     assert kind == __import__("webview").FileDialog.SAVE
14     assert options["save_filename"] == "tatil.pdf"
```

1–6. Gerçek pywebview penceresi yerine **sahte pencere**: aynı adlı metodu var (`create_file_dialog`) ama diyalog
   açmaz, sadece "çağrıldım, şu ayarlarla" diye not alır ve sabit bir yol döndürür. Python'da nesnenin türü
   değil, metodları önemlidir (**ördek tiplemesi**: "ördek gibi ötüyorsa ördektir").
10. `Api`'ye sahte pencere takılır.
11. İki görsel, hedef PDF, birleştir = `True`.
13. Klasör değil **"Farklı Kaydet"** diyaloğu açılmalı (birleştirmede tek dosya çıkar).
14. Önerilen ad ilk görselin adı + `.pdf`.

**Neden önemli?** Diyalog açan kodu gerçek pencereyle test etmek imkânsıza yakın (biri tıklamalı). Sahte nesne,
**bizim kararımızı** (hangi diyalog, hangi ad) test etmemizi sağlar; diyaloğun kendisi pywebview'un işidir.

### 10.8 Kod okuma 5 — `tests/test_smoke.py` ve `test_data.py`'de `parametrize`

```python
# test_smoke.py
1  SAMPLES = Path(__file__).parent / "smoke_samples"
2  def test_smoke_converts_every_sample_to_every_target(tmp_path):
3      assert run(SAMPLES, tmp_path) == 0
4      results = json.loads((tmp_path / "sonuc.json").read_text(encoding="utf-8"))
5      assert {r["file"] for r in results} == {p.name for p in SAMPLES.iterdir()}
```
3. 11 örnek dosyanın her biri, gidebileceği **her** hedefe dönüştürülür; hepsi başarılıysa `0`.
5. Örnek klasöre yeni bir dosya eklenip denetimde atlanırsa kırılır (küme karşılaştırması).

```python
# test_data.py
1  @pytest.mark.parametrize("cell, value", [
2      ("95.5", 95.5),
3      ("95,5", 95.5),
4      ("1.234,56", 1234.56),
5      ("1.2.3", "1.2.3"),
6      ("00,5", "00,5"),
7      ...
8  ])
9  def test_csv_number_styles_are_recognized(tmp_path, cell, value):
10     dst = convert_one(tmp_path, "a.csv", f'deger\n"{cell}"\n', "json")
11     assert json.loads(dst.read_text(encoding="utf-8")) == [{"deger": value}]
```
1. Parametre adları ve girdi listesi; her satır **ayrı bir test** olarak çalışır ve raporlanır
   (`test_csv_number_styles_are_recognized[95,5-95.5]`).
5–6. Sayıya **çevrilmemesi** gerekenler de listede.
10. Tek sütunlu küçük bir CSV yazılır; tırnak içinde, çünkü `95,5`'teki virgül ayırıcı sanılmasın.

### 10.9 Test nasıl oluşturulur? (adım adım tarif)

```mermaid
flowchart LR
  R["🔴 1. Hatayı gösteren<br/>testi yaz → kırmızı"] --> G["🟢 2. En az kodla<br/>düzelt → yeşil"]
  G --> F["🔵 3. Kodu temizle →<br/>hâlâ yeşil"]
  F --> C["💾 4. Bütün testleri çalıştır,<br/>commit"]
  C -.->|"yeni hata / özellik"| R
```

**Gerçek örnek — "PDF→Excel'de 7.500 TL sayı olmuyor" (29 Kasım, commit "PDF -> Excel: birimli sayılar gerçek sayı"):**
1. **Hatayı tarif et:** e-Arşiv faturası Excel'e çevrilince "7.500 TL" hücresi metin kalıyor; toplam alınamıyor.
2. **Hatayı yeniden üreten testi yaz** (`tests/test_office.py`): faturaya benzeyen bir PDF'i kodla çiz, Excel'e
   çevir, hücreyi oku:
   ```python
   invoice = [["Miktar", "Birim Fiyat", "KDV"], ["1 Adet", "7.500 TL", "%20,00"], ...]
   src = make_pdf(tmp_path / "fatura.pdf", [("e-Arşiv Fatura", invoice)])
   convert_files([item(src)], "xlsx", str(tmp_path / "fatura.xlsx"))
   sheet = load_workbook(tmp_path / "fatura.xlsx").active
   cells = [[(c.value, c.number_format) for c in row] for row in sheet.iter_rows(min_row=2)]
   assert cells[0] == [(1, '0 "Adet"'), (7500, '#,##0 "TL"'), (0.2, "0.00%")]
   ```
3. **Çalıştır → kırmızı:** düzeltmeden önce hücre `"7.500 TL"` metni olarak gelir, beklenen `7500` sayısı değil.
   Test hatayı **gerçekten** yakalıyor (kırmızıyı görmeden yazılan test hiçbir şeyi test etmiyor olabilir).
4. **Kodu düzelt:** `office.py`'de `WITH_SIGN` kalıbı, `LIRA_THOUSANDS` istisnası ve `_number_format` (Bölüm 6.7).
5. **Çalıştır → yeşil.** Sonra **bütün** testleri çalıştır: düzeltme CSV'deki `95,5` kuralını bozdu mu?
6. **Akrabalarını ekle:** `$12.50`, `%0,00`, `1.500,00 TL`, ve sayı **olmaması** gerekenler: `İskonto -`,
   `KDV(%20)`, `0532 TL`, `TR1.2`.
7. **Commit.**

**Yeni bir test dosyası şablonu** (`tests/test_yeni.py`):
```python
from convert import convert_files


def test_normal_durum(tmp_path):
    # hazırla
    src = tmp_path / "a.json"
    src.write_text('[{"ad": "Ali"}]', encoding="utf-8")
    # çalıştır
    result = convert_files([{"path": str(src), "name": "a.json", "format": "json"}], "csv", str(tmp_path / "a.csv"))
    # doğrula
    assert result["failed"] == []


def test_kenar_durum_bos_liste(tmp_path):
    ...


def test_hatali_girdi(tmp_path):
    ...
```
Dosya adı `test_` ile başlamalı ve `tests/` içinde olmalı; `pytest` onu kendiliğinden bulur. Tek dosyayı
çalıştırmak için: `.venv\python.exe -m pytest tests/test_yeni.py -v`.

**İyi testin özellikleri:**
- **Adı ne beklendiğini söyler** (`test_broken_file_is_reported_and_others_continue`).
- **Tek bir davranışı** test eder; kırıldığında sebebi belli olur.
- **Kendi verisini üretir** (`make_image`, `make_pdf`), kişisel dosyalara dayanmaz.
- **Bağımsızdır:** `tmp_path` sayesinde testler birbirinin dosyasını görmez.
- **Ortama dürüsttür:** Edge yoksa `skipif` ile atlar, yanlışlıkla kırmızı vermez.

> ✍️ **Kendin dene:** `formats.detect_format` için bir test yaz: `detect_format("foto.JPEG")` ne döndürmeli?
> `detect_format("arsiv.tar.gz")`? Önce cevabı tahmin et, sonra `tests/test_formats.py`'ye ekleyip çalıştır.

### 10.10 Hangi test türü projede var, hangisi yok?

| Tür | Var mı? | Nerede / ne yapılırdı |
|---|---|---|
| Birim testi | ✅ | `test_formats.py`, `test_settings.py` |
| Entegrasyon testi (gerçek dosya) | ✅ | `test_data.py`, `test_documents.py`, `test_office.py`, `test_merge.py` |
| Duman testi (paketlenmiş .exe) | ✅ | `test_smoke.py` + `build.ps1` |
| Sahte nesneyle test | ✅ | `FakeWindow` (`test_merge.py`) |
| Arayüz (React) testi | ❌ | Vitest + React Testing Library ile `App.jsx`'in durumları denenebilirdi |
| Uçtan uca (E2E) test | ❌ (otomatik değil) | Geliştirme sırasında gerçek pywebview penceresi bir betikle sürüldü (CLAUDE.md kuralı); kalıcı bir test dosyası olarak eklenmedi |
| Sürekli entegrasyon (CI) | ❌ | GitHub Actions ile her push'ta `pytest`; ancak bazı testler Windows'a (Arial yazı tipi, Edge) bağlı, Windows çalıştırıcısı gerekir |

<details><summary>🧠 Kendini sına</summary>

1. `tmp_path` olmasaydı testler hangi sorunu yaşardı?
2. `FakeWindow` neyi test etmemizi sağlıyor, neyi sağlamıyor?
3. Kırmızı bir testte önce neyi sorgularsın?
4. `parametrize` ile 11 girdili bir test kaç test olarak sayılır?

**Cevaplar:** 1) Gerçek klasörlere yazar, birbirinin dosyalarını görür, gerçek ayar dosyanı bozabilirdi.
2) Hangi diyaloğun hangi adla istendiğini (bizim kararımız); diyaloğun gerçekten açıldığını değil. 3) Beklenti
doğru mu, yoksa kod mu bozuk? 4) 11.
</details>

---

## 11. Kurulum ve yayınlama

```mermaid
flowchart TD
  A["powershell -ExecutionPolicy Bypass -File build.ps1"] --> B["1. npm run build<br/>ui/src → ui/dist"]
  B --> C["2. PyInstaller FileConverter.spec<br/>→ build/dist/FileConverter/"]
  C --> D["3. FileConverter.exe --smoke<br/>tests/smoke_samples → build/smoke/sonuc.json"]
  D -->|"hata var"| X["DUR: kurma<br/>sonuc.json ve hata.log'a bak"]
  D -->|"hepsi başarılı"| E["4. Çalışan uygulamayı kapat<br/>robocopy /MIR → %LOCALAPPDATA%\\Programs\\FileConverter"]
  E --> F["5. Masaüstü + Başlat menüsü kısayolu<br/>'Dosya Dönüştürücü'"]
```

**İlk kurulum (geliştirme ortamı):**

| Adım | Komut |
|---|---|
| Python ortamı | `.venv` klasörü (conda ile kuruldu, Python 3.12) |
| Python paketleri | `.venv\python.exe -m pip install -r requirements-dev.txt` |
| Arayüz paketleri | `cd ui` → `npm install` |
| Geliştirme modunda çalıştır | `cd ui` → `npm run dev`, ayrı terminalde `.venv\python.exe app\main.py --dev` |
| Testler | `.venv\python.exe -m pytest` |
| Derle + denetle + kur | `powershell -ExecutionPolicy Bypass -File build.ps1` |

**Dağıtım:** Yok. Uygulama yalnızca bu bilgisayar için. Kod GitHub'da saklanıyor.

### 📖 Terimler

| Terim | Açılımı | Ne demek |
|---|---|---|
| Derleme | Build | Kaynak kodu çalıştırılabilir/dağıtılabilir hale getirmek |
| Paketleme | Packaging | Program + kütüphaneler + dosyaları tek klasöre koymak |
| onedir / onefile | — | PyInstaller'ın tek klasör ya da tek `.exe` modu |
| DLL | Dynamic-Link Library | Windows'ta programların paylaştığı derlenmiş kütüphane dosyası |
| `robocopy /MIR` | Robust File Copy, mirror | Hedefi kaynağın birebir aynası yapar (fazlaları siler) |
| ExecutionPolicy | — | Windows'un PowerShell betiklerini çalıştırma izni; `Bypass` bu çalıştırma için izin verir |
| `.lnk` | Link | Windows kısayol dosyası |

### ❓ Neden böyle yaptık?

- **Neden tek `.exe` değil tek klasör?** Tek `.exe` her açılışta içindeki her şeyi önce geçici bir klasöre açar,
  bu da açılışı yavaşlatır. Tek klasörde bu adım yok; açılış yaklaşık 2,5 saniye (9. adımda seçildi, PLAN.md).
- **Neden kurmadan önce `--smoke` denetimi?** PyInstaller bazı dosyaları (DLL'ler, kütüphane verileri) bulamayıp
  pakete koymayabilir; uygulama açılır ama belirli bir dönüşümde çöker. Gerçekten de conda ortamındaki
  `libexpat.dll` (XML okuma) ve `ffi.dll` (pencere) bulunamıyordu; `.spec` dosyasına elle eklendi. Denetim bu tür
  eksikleri **kurulumdan önce** yakalar: bozuk sürüm hiç kurulmaz.
- **Neden `%LOCALAPPDATA%\Programs`?** Yönetici izni gerektirmeyen, kullanıcıya özel program klasörü
  (`C:\Program Files` yönetici ister).
- **Neden çalışan uygulama kapatılıyor?** Windows, açık programın dosyalarının üzerine yazdırmaz; kopyalama yarıda
  kalırdı.

### 🔍 Kilit kod: `FileConverter.spec`

```python
1  a = Analysis(
2      ["app/main.py"],
3      pathex=["app"],
4      datas=[("ui/dist", "ui/dist")],
5      binaries=[(".venv/Library/bin/libexpat.dll", "."), (".venv/Library/bin/ffi.dll", ".")],
6      excludes=["tkinter", "matplotlib", "IPython", "pytest", "openpyxl"],
7  )
8  pyz = PYZ(a.pure)
9  exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="FileConverter",
10           icon="assets/icon.ico", console=False)
11 coll = COLLECT(exe, a.binaries, a.datas, name="FileConverter")
```

2. Başlangıç dosyası; PyInstaller buradan `import`'ları takip ederek gereken her şeyi bulur.
3. `import api`, `import convert` gibi satırlar `app/` içinde aransın.
4. Derlenmiş arayüz pakete `ui/dist` adıyla kopyalanır; `main.py` onu `sys._MEIPASS` altında bulur.
5. Otomatik bulunamayan iki DLL elle eklenir.
6. Kullanılmayan büyük kütüphaneler dışarıda bırakılır (paket küçülür). `openpyxl` yalnızca testlerde kullanılıyor.
9–10. `console=False`: siyah konsol penceresi açılmaz. `icon`: `.exe`'nin simgesi.
11. Tek klasör (`onedir`) çıktısı: `.exe` + DLL'ler + veri dosyaları.

<details><summary>🧠 Kendini sına</summary>

1. `build.ps1` paket denetiminde hata bulursa ne olur?
2. Dil tercihin yeni bir kurulumdan sonra neden kaybolmuyor?
3. `console=False` olunca `print` çıktıları nereye gider?

**Cevaplar:** 1) Kurmadan durur, hatalı dönüşümleri kırmızıyla listeler. 2) Tercih `%APPDATA%`'da, kurulum
`%LOCALAPPDATA%\Programs`'ta; `robocopy /MIR` yalnızca kurulum klasörüne dokunur. 3) `hata.log` dosyasına (Bölüm 8).
</details>

---

## 12. Bir yazılımcı olarak bilmen gerekenler (bu projeden çıkanlar)

| Konu | Projede nasıl göründü | Öğrenmek için anahtar kelime |
|---|---|---|
| **Git** | Her plan adımı ayrı commit; düzeltmeler ayrı commit | "git commit", "atomic commits" |
| **Sanal ortam ve sabit sürümler** | `.venv`, `requirements.txt` içinde `==` | "python venv", "pinning dependencies" |
| **Hibrit masaüstü uygulaması** | React arayüzü + Python motoru + pywebview | "pywebview js_api", "Electron vs Tauri" |
| **React kancaları** | `useState`, `useEffect`, `useCallback`, `useRef` | "React hooks" |
| **Olaylar ve Promise** | `CustomEvent`, `pythonApi()`, `async/await` | "JavaScript events", "Promise" |
| **Dağıtım tablosu** | `CONVERTERS` | "dispatch table python" |
| **Özyineleme** | `_flatten`, `_build`, `_parse`, `_render` | "recursion" |
| **Düzenli ifadeler** | `parse_number`, `WITH_SIGN` | "python regex", regex101.com |
| **Karakter kodlaması** | UTF-8, BOM, windows-1254 | "UTF-8 BOM", "character encoding" |
| **Hata yönetimi ve log** | Kısmi başarısızlık, `hata.log` | "exception handling best practices" |
| **Alt süreç çalıştırma** | Edge'i `subprocess.run` ile çağırmak | "python subprocess" |
| **Paketleme** | PyInstaller, `.spec`, duman testi | "pyinstaller onedir" |
| **i18n ve erişilebilirlik** | `i18n.js`, `aria-label`, `aria-pressed`, `role="status"` | "i18n", "ARIA" |
| **CSS değişkenleriyle tema** | `theme.css`, `data-theme` | "CSS custom properties theming" |
| **Test** | pytest, fixture, parametrize, fake | "pytest fixtures", "test doubles" |

> 💡 **Yapay zekâ ile çalışırken kontrol listesi:** (1) Ne değişti? Diff'e bak. (2) Neden? Commit mesajı
> açıklıyor mu? (3) Testler geçiyor mu? (4) Gerçek pencerede (paketlenmiş uygulamada) denendi mi? (5) Kullanıcının
> dosyası bozuksa ne oluyor? (6) Basit mi, yoksa gereksiz karmaşık mı?

> 💡 **Bilmen gereken:** "Bende çalışıyor" ile "pakette çalışıyor" farklı şeylerdir. Bu projede PyInstaller XML okuma için
> gereken `libexpat.dll`'i kendisi bulamıyordu; testler geliştirme ortamında geçse de pakette XML dönüşümü
> çalışmazdı. Bu yüzden asıl çalışacak hâli (paketi) denetleyen bir adım (`--smoke`) kuruldu.

---

## 13. Kavram sözlüğü

| Kavram | Kısa açıklama |
|---|---|
| **Alt süreç** (subprocess) | Programın başka bir programı (Edge) çalıştırması |
| **BOM** | UTF-8 dosyanın başındaki işaret; Türkçe Excel'in harfleri doğru okumasını sağlar |
| **Callback** | "İşin bitince / her adımda bunu çağır" diye verilen fonksiyon (`on_progress`) |
| **Dağıtım tablosu** | Anahtara göre fonksiyon seçen sözlük (`CONVERTERS`) |
| **Döngüsel içe aktarma** | İki modülün birbirini içe aktarması; fonksiyon içinde içe aktararak çözüldü |
| **Duman testi** | Bütün sistemin kaba "çalışıyor mu" kontrolü (`--smoke`) |
| **Edge case** | Nadir ama hata çıkarabilen girdi |
| **EXIF** | Fotoğrafın içindeki yön, tarih bilgisi |
| **Fixture** | pytest'in teste verdiği hazır malzeme (`tmp_path`) |
| **Headless** | Pencere açmadan çalışan tarayıcı |
| **Hibrit uygulama** | Web arayüzü + yerel motor |
| **i18n** | Internationalization: çok dillilik (i ile n arasında 18 harf) |
| **Kesişim** | İki kümede de olan elemanlar |
| **Kısmi başarısızlık** | Toplu işte bazılarının başarılı bazılarının başarısız olması |
| **Neumorphism** | Işık-gölgeyle kabarık/gömük görünen yumuşak arayüz stili ("C · Yumuşak") |
| **Ördek tiplemesi** | Türüne değil, davranışına (metodlarına) bakılması; `FakeWindow` |
| **Özyineleme** | Fonksiyonun kendini çağırması |
| **Regex** | Metin kalıbı dili |
| **Sahte nesne** | Testte gerçeğinin yerine geçen nesne |
| **Sanal ortam** | Projeye özel Python paket klasörü |
| **Sorumlulukların ayrılması** | Her katmanın/dosyanın tek bir işi olması |
| **WebView2** | Windows'un gömülebilir Edge motoru |

---

## 14. Genel kendini sına (proje sonu)

1. Kullanıcı 3 HEIC fotoğrafı bırakıp "PDF" ve "Tek PDF dosyasında birleştir"i seçti. Dosyaların bırakıldığı
   andan PDF'in kaydedildiği ana kadar her adımı dosya ve fonksiyon adlarıyla anlat.
2. Fotoğraflardan biri bozuk. Kullanıcı ne görür, PDF'te kaç sayfa olur, hata nereye yazılır?
3. "TXT → PDF" dönüşümü eklemek istiyorsun. Hangi dosyalara dokunursun, hangi testleri yazarsın?
4. Bir CSV'deki `0212 555 00 00` telefon numarası JSON'da ne olur? Neden?
5. Test edilmeyen hangi kısımlar var, bunlar için ne önerirsin?

<details><summary>İpuçları</summary>

1. Bölüm 4.1 → `common_targets(["heic","heic","heic"])` → `canMerge` → Bölüm 4.2 → `choose_save_location(...,
   merge=True)` "Farklı Kaydet" → `convert_files(merge=True)` → `_merge_files` → `images_to_pdf` →
   `_collect_pages` → `_page_image` (yön düzeltme) → `_a4_for`.
2. "Dönüştürülemedi: x.heic (dosya okunamadı ya da bozuk)"; 2 sayfa; `_merge_files` `failures`'ı `failed`'a çevirir.
   Dikkat: birleştirmede hata `_collect_pages` içinde yakalandığı için traceback log'a **yazılmaz**, yalnızca
   mesaj arayüze gider.
3. `formats.TARGETS` (+ `"txt": ["pdf"]`), `convert.CONVERTERS`, `DropZone.jsx → SUPPORTED`; dönüştürücü
   (ör. metni HTML'e sarıp `print_to_pdf`); `test_formats.py`'deki plan testi ve yeni bir dönüşüm testi;
   `tests/smoke_samples/`'a örnek `.txt`.
4. Metin kalır: boşluklu yazılış hiçbir sayı kalıbına uymaz (ayrıca başta sıfır var).
5. Bölüm 10.10: React arayüz testleri, otomatik uçtan uca pencere testi, CI.
</details>

---

## 15. Değişiklik ve öğrenme günlüğü

```mermaid
timeline
  title Proje zaman çizelgesi
  27 Kasım : 1. Ortam ve iskelet : 2. C · Yumuşak tasarımı : 3. Sürükle-bırak, dil, tema : 4. Görsel dönüşümleri
  29 Kasım : PNG/JPG → ICO : 5. JSON ↔ CSV/XML, Türkçe sayılar : 6. PDF ve HTML : 7. Birleştirme : 8. PDF → Word/Excel/PowerPoint
  1 Aralık : 9. Paketleme, kısayol : Yeni simge, 680 px pencere : hata.log : Proje tamamlandı
  8 Aralık : CLAUDE.md : Öğretici : GitHub
```

### 2026-11-27 — Ortam, tasarım, iskelet, görseller (1–4. adımlar)
- **Yapılan:** `.venv` ve React iskeleti; üç tasarım yönünden "C · Yumuşak" seçildi; sürükle-bırak, format algılama,
  ortak hedefler, TR/EN ve tema düğmeleri (tercih `settings.json`'da); PNG/JPG/WEBP/HEIC/ICO dönüşümleri.
- **Öğrenilen:** pywebview köprüsü (`js_api`, `pywebviewready`), bırakılan dosyanın tam yolunun neden yalnızca
  Python'a geldiği, CSS değişkenleriyle tema, EXIF yönü, saydamlığın JPG'de beyaza boyanması.

### 2026-11-29 — Veri, PDF, birleştirme, Office (5–8. adımlar)
- **Yapılan:** PNG/JPG → ICO; JSON ↔ CSV/XML (düzleştirme, `;` ve BOM, Türkçe/İngilizce sayı biçimleri);
  PDF ↔ JPG, PDF → JSON, HTML/JSON → PDF (Edge); görselleri tek PDF/Word'de birleştirme, sıralama okları,
  ilerleme sayacı; PDF → Word/Excel/PowerPoint, Excel'de birimli sayıların gerçek sayı olması. Düzeltmeler:
  dönüşenler listeden çıkıyor, sürükleme vurgusu takılı kalmıyor.
- **Öğrenilen:** Düzenli ifadeler, özyineleme, dağıtım tablosu, karakter kodlamaları (UTF-8, BOM, windows-1254),
  headless tarayıcı, kısmi başarısızlık, `parametrize`, sahte nesne.

### 2026-12-01 — Paketleme ve bitiş (9. adım)
- **Yapılan:** PyInstaller tek klasör paketi, `build.ps1` (derle → `--smoke` denetimi → kur → kısayol), eksik DLL'ler
  `.spec`'e eklendi; yeni uygulama simgesi; pencere 680 px; başarısız dönüşümün sebebi `hata.log`'a yazılıyor.
- **Öğrenilen:** "Testte çalışıyor" ≠ "pakette çalışıyor"; duman testi; konsolsuz programda log; onedir ve onefile
  farkı; `%APPDATA%` ve `%LOCALAPPDATA%` ayrımı.

### 2026-12-08 — Belgeler ve GitHub
- **Yapılan:** `CLAUDE.md` (proje özeti, komutlar, kurallar). **Bu öğretici yazıldı:** her bölüme terimler, "neden"
  cevapları ve kilit kod; Testler bölümü satır satır, gerçek geçen ve kırılan test çıktısıyla. İndirilebilir hâli:
  `docs/OGRETICI.html` ve `docs/OGRETICI.pdf` (`.venv\python.exe -I docs\ogretici_html.py` ile yeniden üretilir).
- **Öğrenilen:** Kodu okuyarak belgelemek; bir projeyi başkasına anlatılabilir hale getirmek.
