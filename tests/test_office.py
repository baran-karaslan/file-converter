"""8. adım: PDF -> Word, Excel ve PowerPoint."""

import pymupdf
import pytest
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Pt

from convert import convert_files

FONT = dict(fontname="arial", fontfile=r"C:\Windows\Fonts\arial.ttf")


def item(path):
    return {"path": str(path), "name": path.name, "format": "pdf"}


def draw_table(page, rows, top=150):
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            rect = pymupdf.Rect(72 + c * 140, top + r * 24, 72 + (c + 1) * 140, top + (r + 1) * 24)
            page.draw_rect(rect, color=(0, 0, 0), width=0.8)
            page.insert_text((rect.x0 + 5, rect.y1 - 7), cell, fontsize=11, **FONT)


def make_pdf(path, pages, size=None):
    """pages: her sayfa için (başlık, tablo satırları ya da None)."""
    doc = pymupdf.open()
    for title, rows in pages:
        page = doc.new_page(**({"width": size[0], "height": size[1]} if size else {}))
        page.insert_text((72, 100), title, fontsize=18, **FONT)
        if rows:
            draw_table(page, rows)
    doc.save(path)
    return path


MENU = [["Ürün", "Fiyat", "Kod"], ["Mercimek Çorbası", "80", "0532"], ["Kabak Tatlısı", "95,5", "A-1"],
        ["Toplam", "1.234,56", ""]]


# ---------- PDF -> Word ----------

def test_pdf_to_word_keeps_text_and_table(tmp_path):
    src = make_pdf(tmp_path / "menu.pdf", [("Haftalık Menü Şubat", MENU)])
    result = convert_files([item(src)], "docx", str(tmp_path / "menu.docx"))
    assert result == {"done": ["menu.docx"], "failed": []}
    doc = Document(tmp_path / "menu.docx")
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Haftalık Menü Şubat" in text
    assert len(doc.tables) == 1
    cells = [cell.text.strip() for row in doc.tables[0].rows for cell in row.cells]
    assert "Mercimek Çorbası" in cells and "95,5" in cells


def test_pdf_to_word_reports_broken_pdf(tmp_path):
    src = tmp_path / "bozuk.pdf"
    src.write_bytes(b"%PDF-1.4 sahte")
    result = convert_files([item(src)], "docx", str(tmp_path / "bozuk.docx"))
    assert result["failed"][0]["reason"] == "error"
    assert not (tmp_path / "bozuk.docx").exists()


# ---------- PDF -> Excel ----------

def test_pdf_to_excel_one_sheet_per_table_with_real_numbers(tmp_path):
    second = [["Gün", "Adet"], ["Pazartesi", "12"], ["Salı", "7"]]
    src = make_pdf(tmp_path / "rapor.pdf", [("Menü", MENU), ("Satış", second)])
    result = convert_files([item(src)], "xlsx", str(tmp_path / "rapor.xlsx"))
    assert result == {"done": ["rapor.xlsx"], "failed": []}
    book = load_workbook(tmp_path / "rapor.xlsx")
    assert book.sheetnames == ["Sayfa 1 - Tablo 1", "Sayfa 2 - Tablo 1"]
    sheet = book["Sayfa 1 - Tablo 1"]
    rows = [[cell.value for cell in row] for row in sheet.iter_rows()]
    assert rows[0] == ["Ürün", "Fiyat", "Kod"]
    assert rows[1] == ["Mercimek Çorbası", 80, "0532"]  # başında sıfır olan kod metin kalır
    assert rows[2] == ["Kabak Tatlısı", 95.5, "A-1"]
    assert rows[3] == ["Toplam", 1234.56, None]
    assert sheet["A1"].font.b  # başlık kalın
    assert sheet.column_dimensions["A"].width > sheet.column_dimensions["C"].width


def test_numbers_with_currency_percent_and_unit_become_real_numbers(tmp_path):
    invoice = [["Miktar", "Birim Fiyat", "KDV"], ["1 Adet", "7.500 TL", "%20,00"],
               ["2 Adet", "$12.50", "%0,00"], ["1.500,00 TL", "0,00 TL", "TR1.2"],
               ["İskonto -", "KDV(%20)", "0532 TL"]]
    src = make_pdf(tmp_path / "fatura.pdf", [("e-Arşiv Fatura", invoice)])
    convert_files([item(src)], "xlsx", str(tmp_path / "fatura.xlsx"))
    sheet = load_workbook(tmp_path / "fatura.xlsx").active
    cells = [[(c.value, c.number_format) for c in row] for row in sheet.iter_rows(min_row=2)]
    assert cells[0] == [(1, '0 "Adet"'), (7500, '#,##0 "TL"'), (0.2, "0.00%")]
    assert cells[1] == [(2, '0 "Adet"'), (12.5, '"$"0.00'), (0, "0.00%")]
    assert cells[2][:2] == [(1500, '#,##0.00 "TL"'), (0, '0.00 "TL"')]
    # sayı olmayanlar ve başında sıfır olanlar metin kalır
    assert [v for v, _ in cells[3]] == ["İskonto -", "KDV(%20)", "0532 TL"]
    assert cells[2][2][0] == "TR1.2"


def test_pdf_without_tables_gives_text_lines(tmp_path):
    src = make_pdf(tmp_path / "yazi.pdf", [("Birinci sayfa", None), ("İkinci sayfa", None)])
    convert_files([item(src)], "xlsx", str(tmp_path / "yazi.xlsx"))
    book = load_workbook(tmp_path / "yazi.xlsx")
    assert book.sheetnames == ["Metin"]
    rows = [[cell.value for cell in row] for row in book["Metin"].iter_rows()]
    assert rows == [["Sayfa", "Metin"], [1, "Birinci sayfa"], [2, "İkinci sayfa"]]


# ---------- PDF -> PowerPoint ----------

def test_pdf_to_powerpoint_one_picture_slide_per_page(tmp_path):
    src = make_pdf(tmp_path / "sunum.pdf", [("Giriş", None), ("Rakamlar", MENU), ("Teşekkürler", None)],
                   size=(960, 540))  # 16:9 sunum
    result = convert_files([item(src)], "pptx", str(tmp_path / "sunum.pptx"))
    assert result == {"done": ["sunum.pptx"], "failed": []}
    deck = Presentation(tmp_path / "sunum.pptx")
    assert len(deck.slides) == 3
    assert (deck.slide_width, deck.slide_height) == (Pt(960), Pt(540))
    for slide in deck.slides:
        shapes = list(slide.shapes)
        assert len(shapes) == 1 and shapes[0].shape_type == MSO_SHAPE_TYPE.PICTURE
        assert (shapes[0].width, shapes[0].height) == (deck.slide_width, deck.slide_height)


def test_a4_pdf_gives_a4_slides(tmp_path):
    src = make_pdf(tmp_path / "belge.pdf", [("A4 belge", None)])
    convert_files([item(src)], "pptx", str(tmp_path / "belge.pptx"))
    deck = Presentation(tmp_path / "belge.pptx")
    assert (deck.slide_width, deck.slide_height) == (Pt(595), Pt(842))


@pytest.mark.parametrize("target", ["xlsx", "pptx"])
def test_broken_pdf_is_reported(tmp_path, target):
    src = tmp_path / "bozuk.pdf"
    src.write_bytes(b"%PDF-1.4 sahte")
    result = convert_files([item(src)], target, str(tmp_path / f"bozuk.{target}"))
    assert result["failed"][0]["reason"] == "error"
    assert not (tmp_path / f"bozuk.{target}").exists()
