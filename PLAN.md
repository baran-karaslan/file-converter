# File Converter: Plan

Sadece senin bilgisayarında çalışacak, masaüstü simgesiyle açılan, internetsiz bir dosya dönüştürücü.

## Teknoloji
- **Arayüz:** React (Vite ile derlenir)
- **Dönüşüm motoru:** Python
- **Pencere:** pywebview (Windows'taki Edge motorunu kullanır, ayrıca tarayıcı gerekmez)
- **Paketleme:** PyInstaller ile tek klasör (`%LOCALAPPDATA%\Programs\FileConverter`), masaüstünde ve Başlat menüsünde "Dosya Dönüştürücü" kısayolu, kendi simgesi. Tek .exe yerine klasör seçildi: yaklaşık 2,5 saniyede açılıyor (9. adımda seçildi). Yeniden derleyip kurmak için: `powershell -ExecutionPolicy Bypass -File build.ps1`

## Dönüşüm listesi (kesinleşen)
| Kaynak | Hedef | Not |
|---|---|---|
| PDF | Word | Sadece metin içeren PDF'ler. Görünüm korunur ve metin düzenlenebilir. Taranmış (resim) PDF ilk sürümde yok |
| PDF | Excel | PDF'teki tablolar aktarılır |
| PDF | PowerPoint | Her sayfa, sayfanın birebir görüntüsü olan bir slayt olur; yazılar düzenlenemez (8. adımda seçildi) |
| PDF | JSON | Basit hal: sayfa sayfa metin ve tablolar |
| PDF ↔ JPG | | Çok sayfalı PDF'te her sayfa ayrı bir JPG olur |
| JSON ↔ CSV | | İç içe JSON düzleştirilir |
| JSON ↔ XML | | |
| JSON → PDF | | Okunaklı bir rapor görünümüyle |
| HTML → PDF | | |
| PNG ↔ JPG, WEBP ↔ JPG | | |
| HEIC → JPG, ICO → JPG | | |
| PNG → ICO, JPG → ICO | | 29 Kasım'da eklendi. Kare saydam zemin, 16–256 px boyutlar. |
| JPG, PNG, WEBP, HEIC → PDF ve Word | | 7. adımda eklendi. Her görsel yönüne uygun A4 sayfa olur; birden çok görsel tek dosyada birleştirilebilir. |

**Toplu işlem:**
- Çok dosyayı tek seferde dönüştürme (10 PNG → 10 JPG)
- Çok görseli tek dosyada birleştirme (5 görsel → 1 PDF ya da 1 Word)

**Arayüz seçenekleri:**
- **Dil:** Türkçe / İngilizce, bir butonla geçiş
- **Tema:** Karanlık / Aydınlık, ayrı bir butonla geçiş
- Son seçilen dil ve tema hatırlanır, uygulama bir sonraki açılışta onlarla başlar

**Çıkarılanlar:** Word, Excel ve PowerPoint → PDF dönüşümleri (bu programların kendi "Farklı Kaydet" özelliği yapıyor). Eski projeden kalan TXT→PDF, PDF→PNG ve WEBP↔PNG.

## Adım adım ilerleme
Her adımın sonunda örnek dosyalarla test edeceğiz. Bir sonraki adıma senin onayınla geçeceğiz.

1. **Ortam kurulumu:** Python ve Node sürümlerini kontrol et, projeye özel bir Python ortamı (venv) ve React iskeleti kur.
   → Kontrol: boş pencere masaüstünde açılıyor.
2. **Tasarım:** UI/UX Pro Max skill'iyle 2-3 tasarım yönü çıkar, sen seç. Her yönün karanlık ve aydınlık hali birlikte tasarlanır.
   → Kontrol: seçtiğin tasarım iki temada da ekranda.
3. **İskelet:** sürükle-bırak ve dosya seçme, formatı otomatik algılama, uygun hedef formatları gösterme, kaydetme konumu seçme. Dil (TR/EN) ve tema (karanlık/aydınlık) butonları da bu adımda eklenir. Tüm metinler baştan iki dilde yazılır.
   → Kontrol: dosya bırakınca doğru seçenekler çıkıyor. Butonlar dili ve temayı değiştiriyor, seçim kapatıp açınca da korunuyor.
4. **Görsel dönüşümleri:** PNG/JPG/WEBP/HEIC/ICO.
   → Kontrol: senin örnek görsellerinle.
5. **Veri dönüşümleri:** JSON ↔ CSV/XML.
   → Kontrol: düz ve iç içe JSON örnekleriyle.
6. **PDF ve HTML dönüşümleri:** JPG→PDF, PDF→JPG, JSON→PDF, HTML→PDF, PDF→JSON.
   → Kontrol: tek ve çok sayfalı PDF ile.
7. **Toplu işlem ve birleştirme:** çok dosya → çok dosya, çok görsel → tek PDF ya da Word.
   → Kontrol: 5 görsel → 1 PDF.
8. **PDF → Word / Excel / PowerPoint.**
   → Kontrol: metin, tablo ve sunum içeren PDF örnekleriyle.
9. **Paketleme:** kurulum klasörü, masaüstü ve Başlat menüsü kısayolu, uygulama simgesi (C · Belgeden belgeye).
   → Kontrol: simgeye tıklayınca uygulama açılıyor, her şey internetsiz çalışıyor.

## Seçilen tasarım (2. adım)
**C · Yumuşak (Neumorphism):** Kenarlık yok, öğeler ışık ve gölgeyle kabarık ya da gömük görünüyor, köşeler yuvarlak.
- **Karanlık tema:** Zemin #23201E, vurgu rengi turuncu #FB923C
- **Aydınlık tema:** Zemin #ECEEF1, vurgu rengi vişne çürüğü #7B2D3B
- **Nokta deseni:** Sadece sürükle-bırak alanında, küçük ve sık
- **Yazı tipleri:** Başlıklarda Outfit, metinde Inter. İkisi de uygulamaya gömülü.
- **İkonlar:** Phosphor

Renklerin hepsi `ui/src/theme.css` dosyasında.

## Proje bitince
Proje 1 Aralık 2026'da tamamlandı. `PLAN.md` ve `ornek_dosyalar` saklanıyor (Baran'ın kararı).
