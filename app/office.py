"""PDF -> Word, Excel ve PowerPoint (8. adım).

- Word: pdf2docx sayfa düzenini (paragraflar, tablolar, görseller) yeniden kurar; metin düzenlenebilir.
- Excel: PDF'teki her tablo ayrı bir sekme; sayılar (95,5 ve 1.234,56 dahil) gerçek sayı olur.
  Hiç tablo yoksa metin satır satır "Metin" sekmesine yazılır.
- PowerPoint: her sayfa, sayfanın birebir görüntüsü olan bir slayt (yazılar düzenlenemez).
"""

import io
import logging

import pymupdf
import xlsxwriter
from pdf2docx import Converter
from pptx import Presentation
from pptx.util import Pt

from data import parse_number
from documents import clean_text

# pdf2docx içe aktarılırken kök kaydediciyi INFO'ya ayarlıyor; sayfa sayfa ilerleme yazılarını sustur.
logging.getLogger().setLevel(logging.WARNING)

SLIDE_DPI = 200


# ---------- Word ----------

def pdf_to_docx(src, dst, target):
    converter = Converter(str(src))
    try:
        converter.convert(str(dst))
    finally:
        converter.close()


# ---------- Excel ----------

def _cell_value(text):
    if text is None:
        return None
    text = clean_text(text).strip()
    number = parse_number(text)
    return text if number is None else number


def _write_rows(book, name, rows, bold):
    sheet = book.add_worksheet(name)
    widths = {}
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            if value is None or value == "":
                continue
            sheet.write(r, c, value, bold if r == 0 else None)
            longest = max(len(line) for line in str(value).splitlines() or [""])
            widths[c] = max(widths.get(c, 0), longest)
    for c, width in widths.items():
        sheet.set_column(c, c, min(width + 2, 60))


def pdf_to_xlsx(src, dst, target):
    with pymupdf.open(src) as doc:
        tables = [
            (page.number + 1, index, table.extract())
            for page in doc
            for index, table in enumerate(page.find_tables().tables, start=1)
        ]
        lines = [
            (page.number + 1, line.strip())
            for page in doc
            for line in clean_text(page.get_text()).splitlines()
            if line.strip()
        ]
    book = xlsxwriter.Workbook(str(dst))
    bold = book.add_format({"bold": True})
    if tables:
        for page_number, index, rows in tables:
            values = [[_cell_value(cell) for cell in row] for row in rows]
            _write_rows(book, f"Sayfa {page_number} - Tablo {index}", values, bold)
    else:
        _write_rows(book, "Metin", [["Sayfa", "Metin"], *[[p, line] for p, line in lines]], bold)
    book.close()


# ---------- PowerPoint ----------

def pdf_to_pptx(src, dst, target):
    with pymupdf.open(src) as doc:
        first = doc[0].rect
        deck = Presentation()
        deck.slide_width, deck.slide_height = Pt(first.width), Pt(first.height)
        blank = deck.slide_layouts[6]
        for page in doc:
            pix = page.get_pixmap(dpi=SLIDE_DPI, alpha=False)
            image = io.BytesIO(pix.tobytes("jpeg", jpg_quality=90))
            slide = deck.slides.add_slide(blank)
            # Farklı boyutlu sayfalar slayta oranı bozulmadan, ortalanarak sığdırılır.
            scale = min(deck.slide_width / Pt(page.rect.width), deck.slide_height / Pt(page.rect.height))
            width, height = int(Pt(page.rect.width) * scale), int(Pt(page.rect.height) * scale)
            slide.shapes.add_picture(
                image, (deck.slide_width - width) // 2, (deck.slide_height - height) // 2, width, height
            )
    deck.save(str(dst))
