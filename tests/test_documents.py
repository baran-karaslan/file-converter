import json

import pymupdf
import pytest
from PIL import Image

from convert import convert_files
from documents import find_edge


def item(path):
    return {"path": str(path), "name": path.name, "format": path.suffix.lstrip(".").lower()}


def make_pdf(path, pages):
    """Her eleman bir sayfanın metni; metin sayfanın sol üstüne yazılır."""
    doc = pymupdf.open()
    for text in pages:
        page = doc.new_page()  # A4
        # PDF'in yerleşik yazı tipi "İ" harfini içermez; Türkçe metin için Arial gömülür.
        page.insert_text((72, 72), text, fontsize=14, fontname="arial", fontfile=r"C:\Windows\Fonts\arial.ttf")
    doc.save(path)
    return path


def make_table_pdf(path, rows):
    """Çizgili bir tablo çizer; PyMuPDF çizgilerden tabloyu bulur."""
    doc = pymupdf.open()
    page = doc.new_page()
    x0, y0, w, h = 72, 100, 120, 24
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            rect = pymupdf.Rect(x0 + c * w, y0 + r * h, x0 + (c + 1) * w, y0 + (r + 1) * h)
            page.draw_rect(rect, color=(0, 0, 0), width=1)
            page.insert_text((rect.x0 + 4, rect.y1 - 7), cell, fontsize=11)
    doc.save(path)
    return path


# ---------- JPG -> PDF ----------

@pytest.mark.parametrize("size, landscape", [((600, 900), False), ((900, 600), True)])
def test_jpg_to_pdf_is_one_a4_page_in_image_orientation(tmp_path, size, landscape):
    src = tmp_path / "foto.jpg"
    Image.new("RGB", size, (200, 30, 30)).save(src)
    result = convert_files([item(src)], "pdf", str(tmp_path / "foto.pdf"))
    assert result["failed"] == []
    with pymupdf.open(tmp_path / "foto.pdf") as doc:
        assert doc.page_count == 1
        rect = doc[0].rect
        assert sorted((round(rect.width), round(rect.height))) == [595, 842]  # A4
        assert (rect.width > rect.height) == landscape
        assert len(doc[0].get_images()) == 1


def test_jpg_to_pdf_applies_phone_rotation(tmp_path):
    src = tmp_path / "telefon.jpg"
    exif = Image.Exif()
    exif[0x0112] = 6  # 90 derece döndürülmüş çekim
    Image.new("RGB", (900, 600), (0, 0, 255)).save(src, exif=exif)
    convert_files([item(src)], "pdf", str(tmp_path / "telefon.pdf"))
    with pymupdf.open(tmp_path / "telefon.pdf") as doc:
        assert doc[0].rect.height > doc[0].rect.width  # dik görsel -> dik sayfa


# ---------- PDF -> JPG ----------

def test_single_page_pdf_to_jpg_uses_chosen_name(tmp_path):
    src = make_pdf(tmp_path / "fatura.pdf", ["Sayfa 1"])
    result = convert_files([item(src)], "jpg", str(tmp_path / "secilen.jpg"))
    assert result == {"done": ["secilen.jpg"], "failed": []}
    with Image.open(tmp_path / "secilen.jpg") as img:
        assert img.format == "JPEG"
        assert img.size == (1653, 2339)  # A4, 200 DPI


def test_multi_page_pdf_to_jpg_numbers_each_page(tmp_path):
    src = make_pdf(tmp_path / "rapor.pdf", ["Bir", "İki", "Üç"])
    result = convert_files([item(src)], "jpg", str(tmp_path / "rapor.jpg"))
    assert result["done"] == ["rapor-1.jpg", "rapor-2.jpg", "rapor-3.jpg"]
    assert not (tmp_path / "rapor.jpg").exists()


def test_page_images_do_not_overwrite_existing_files(tmp_path):
    src = make_pdf(tmp_path / "rapor.pdf", ["Bir", "İki"])
    (tmp_path / "rapor-1.jpg").write_bytes(b"eski")
    result = convert_files([item(src)], "jpg", str(tmp_path / "rapor.jpg"))
    assert result["done"] == ["rapor-1 (1).jpg", "rapor-2.jpg"]
    assert (tmp_path / "rapor-1.jpg").read_bytes() == b"eski"


def test_broken_pdf_is_reported(tmp_path):
    src = tmp_path / "bozuk.pdf"
    src.write_bytes(b"%PDF-1.4 sahte")
    result = convert_files([item(src)], "jpg", str(tmp_path / "bozuk.jpg"))
    assert result["failed"][0]["reason"] == "error"


# ---------- PDF -> JSON ----------

def test_pdf_to_json_has_text_per_page(tmp_path):
    src = make_pdf(tmp_path / "belge.pdf", ["Merhaba dünya", "İkinci sayfa"])
    convert_files([item(src)], "json", str(tmp_path / "belge.json"))
    data = json.loads((tmp_path / "belge.json").read_text(encoding="utf-8"))
    assert data["file"] == "belge.pdf"
    assert data["page_count"] == 2
    assert [p["page"] for p in data["pages"]] == [1, 2]
    assert data["pages"][0]["text"] == "Merhaba dünya"
    assert data["pages"][1]["text"] == "İkinci sayfa"
    assert data["pages"][0]["tables"] == []


def test_pdf_to_json_finds_tables(tmp_path):
    rows = [["Urun", "Fiyat"], ["Corba", "80"], ["Pide", "220"]]
    src = make_table_pdf(tmp_path / "tablo.pdf", rows)
    convert_files([item(src)], "json", str(tmp_path / "tablo.json"))
    data = json.loads((tmp_path / "tablo.json").read_text(encoding="utf-8"))
    assert data["pages"][0]["tables"] == [rows]


# ---------- HTML -> PDF ve JSON -> PDF (Edge) ----------

needs_edge = pytest.mark.skipif(find_edge() is None, reason="Microsoft Edge kurulu değil")


@needs_edge
def test_html_to_pdf(tmp_path):
    src = tmp_path / "sayfa.html"
    src.write_text("<html><body><h1>Fatura</h1><p>Toplam: 1.250,00 TL — Şükrü</p></body></html>", encoding="utf-8")
    result = convert_files([item(src)], "pdf", str(tmp_path / "sayfa.pdf"))
    assert result["failed"] == []
    with pymupdf.open(tmp_path / "sayfa.pdf") as doc:
        text = doc[0].get_text()
    assert "Fatura" in text and "Şükrü" in text
    assert "file:" not in text  # tarayıcının üst/alt bilgisi (adres, tarih) basılmaz


def page_size(path):
    with pymupdf.open(path) as doc:
        return round(doc[0].rect.width), round(doc[0].rect.height)


@needs_edge
def test_html_to_pdf_uses_a4_by_default(tmp_path):
    src = tmp_path / "sayfa.html"
    src.write_text("<!doctype html><html><head><title>x</title></head><body>A4</body></html>", encoding="utf-8")
    convert_files([item(src)], "pdf", str(tmp_path / "sayfa.pdf"))
    assert page_size(tmp_path / "sayfa.pdf") == (595, 842)


@needs_edge
def test_html_own_page_size_is_respected(tmp_path):
    src = tmp_path / "sayfa.html"
    src.write_text("<html><head><style>@page { size: A5 landscape; }</style></head><body>A5</body></html>", encoding="utf-8")
    convert_files([item(src)], "pdf", str(tmp_path / "sayfa.pdf"))
    assert page_size(tmp_path / "sayfa.pdf") == (595, 420)


@needs_edge
def test_html_in_windows_1254_keeps_turkish_letters(tmp_path):
    src = tmp_path / "eski.html"
    page = '<html><head><meta charset="windows-1254"></head><body>Şükrü Işık</body></html>'
    src.write_bytes(page.encode("cp1254"))
    convert_files([item(src)], "pdf", str(tmp_path / "eski.pdf"))
    with pymupdf.open(tmp_path / "eski.pdf") as doc:
        assert "Şükrü Işık" in doc[0].get_text()


@needs_edge
def test_html_with_turkish_path_and_local_image(tmp_path):
    folder = tmp_path / "Belgeler ğüşıöç"
    folder.mkdir()
    Image.new("RGB", (50, 50), (255, 0, 0)).save(folder / "logo.png")
    src = folder / "sayfa.html"
    src.write_text('<html><body><img src="logo.png"><p>Logo</p></body></html>', encoding="utf-8")
    result = convert_files([item(src)], "pdf", str(folder / "çıktı.pdf"))
    assert result["failed"] == []
    with pymupdf.open(folder / "çıktı.pdf") as doc:
        assert len(doc[0].get_images()) == 1


@needs_edge
def test_json_to_pdf_report(tmp_path):
    data = {
        "lokanta": "Kent Lokantası",
        "acik": True,
        "yemekler": [{"ad": "Mercimek Çorbası", "fiyat": 80}, {"ad": "Pide", "fiyat": 220, "not": "<acılı>"}],
        "etiketler": ["ev yemeği", "pide"],
    }
    src = tmp_path / "menu.json"
    src.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    result = convert_files([item(src)], "pdf", str(tmp_path / "menu.pdf"))
    assert result["failed"] == []
    with pymupdf.open(tmp_path / "menu.pdf") as doc:
        text = " ".join(page.get_text() for page in doc)
    for expected in ("menu.json", "Kent Lokantası", "Mercimek Çorbası", "220", "<acılı>", "ev yemeği", "true"):
        assert expected in text
