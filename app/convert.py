"""Dönüşüm motoru: dosyaları hedef formata çevirip kaydeder.

Her dönüşüm (kaynak, hedef) çiftiyle CONVERTERS tablosuna kayıtlıdır.
Tabloda olmayan çiftler "not_ready" (henüz eklenmedi) olarak bildirilir.
"""

from pathlib import Path

import pillow_heif
from PIL import Image, ImageOps

import data
import documents

pillow_heif.register_heif_opener()

# ---------- Görseller (4. adım) ----------

PIL_FORMATS = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP"}
SAVE_OPTIONS = {"jpg": {"quality": 92}, "webp": {"quality": 90}, "png": {}}


def _to_rgb_on_white(img):
    """Saydam alanları beyaza boyar (JPG saydamlık desteklemez)."""
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        background = Image.new("RGB", rgba.size, (255, 255, 255))
        background.paste(rgba, mask=rgba.getchannel("A"))
        return background
    return img.convert("RGB")


def convert_image(src, dst, target):
    with Image.open(src) as img:
        # ICO'da Pillow varsayılan olarak en büyük boyutu açar.
        img = ImageOps.exif_transpose(img)  # telefon fotoğraflarının yönü
        if target == "jpg":
            img = _to_rgb_on_white(img)
        elif img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.getbands() or "transparency" in img.info else "RGB")
        img.save(dst, PIL_FORMATS[target], **SAVE_OPTIONS[target])


ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)  # Windows'un kullandığı boyutlar; 256 ICO'nun üst sınırı


def convert_to_ico(src, dst, target):
    """Görseli saydam kare bir zemine ortalar ve görselden büyük olmayan tüm standart boyutlarla kaydeder."""
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img).convert("RGBA")
        side = max(img.size)
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
        sizes = [(s, s) for s in ICO_SIZES if s <= side] or [(side, side)]
        square.save(dst, "ICO", sizes=sizes)


CONVERTERS = {
    ("png", "ico"): convert_to_ico,
    ("jpg", "ico"): convert_to_ico,
    ("png", "jpg"): convert_image,
    ("webp", "jpg"): convert_image,
    ("heic", "jpg"): convert_image,
    ("ico", "jpg"): convert_image,
    ("jpg", "png"): convert_image,
    ("jpg", "webp"): convert_image,
    ("json", "csv"): data.json_to_csv,
    ("csv", "json"): data.csv_to_json,
    ("json", "xml"): data.json_to_xml,
    ("xml", "json"): data.xml_to_json,
    ("jpg", "pdf"): documents.jpg_to_pdf,
    ("pdf", "jpg"): documents.pdf_to_jpg,
    ("pdf", "json"): documents.pdf_to_json,
    ("html", "pdf"): documents.html_to_pdf,
    ("json", "pdf"): documents.json_to_pdf,
}

# ---------- Ortak işlemler ----------


def unique_path(path):
    """Dosya varsa sonuna (1), (2)... ekler; çoklu dönüşümde hiçbir dosyanın üzerine yazılmaz."""
    path = Path(path)
    candidate, n = path, 1
    while candidate.exists():
        candidate = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    return candidate


def output_path(src, target, place, single):
    """Tek dosyada kullanıcının seçtiği yol, çok dosyada seçilen klasör + kaynak adı."""
    if single:
        return Path(place)
    return Path(place) / f"{Path(src).stem}.{target}"


def convert_files(files, target, place):
    """Dosyaları sırayla dönüştürür. Bir dosyadaki hata diğerlerini durdurmaz."""
    done, failed = [], []
    single = len(files) == 1
    for file in files:
        converter = CONVERTERS.get((file["format"], target))
        if converter is None:
            failed.append({"name": file["name"], "reason": "not_ready", "detail": ""})
            continue
        dst = output_path(file["path"], target, place, single)
        if not single:  # tek dosyada üzerine yazma onayını "Farklı Kaydet" penceresi zaten alır
            dst = unique_path(dst)
        try:
            # Birden çok dosya yazan dönüşümler (PDF -> sayfa sayfa JPG) yazdıklarının listesini döndürür.
            written = converter(file["path"], dst, target) or [dst]
        except Exception as exc:  # bozuk ya da okunamayan dosya
            dst.unlink(missing_ok=True)
            failed.append({"name": file["name"], "reason": "error", "detail": str(exc)})
            continue
        done.extend(path.name for path in written)
    return {"done": done, "failed": failed}
