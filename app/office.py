"""PDF -> Word, Excel ve PowerPoint (8. adım).

- Word: pdf2docx sayfa düzenini (paragraflar, tablolar, görseller) yeniden kurar; metin düzenlenebilir.
- Excel: PDF'teki her tablo ayrı bir sekme; sayılar (95,5 ve 1.234,56 dahil) gerçek sayı olur.
  Hiç tablo yoksa metin satır satır "Metin" sekmesine yazılır.
- PowerPoint: her sayfa, sayfanın birebir görüntüsü olan bir slayt (yazılar düzenlenemez).
"""

import io
import logging
import re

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

# "7.500 TL", "%20,00", "$12.50", "1 Adet": sayının önünde ya da arkasında para birimi, yüzde ya da birim.
WITH_SIGN = re.compile(r"(?P<pre>[%$€£₺])?\s?(?P<num>-?\d[\d.,]*)\s?(?P<post>%|[$€£₺]|[^\W\d_]{1,6})?")
LIRA_THOUSANDS = re.compile(r"-?[1-9]\d{0,2}(\.\d{3})+")  # TL'de "7.500" yedi bin beş yüzdür


def _number_format(num, value, sign, before):
    """Kaynaktaki yazılışı koruyan Excel biçimi: binlik ayırıcı, ondalık hane sayısı, işaret."""
    separators = num.count(".") + num.count(",")
    grouped = separators > (1 if isinstance(value, float) else 0)
    decimals = len(re.split(r"[.,]", num)[-1]) if isinstance(value, float) else 0
    code = ("#,##0" if grouped else "0") + ("." + "0" * decimals if decimals else "")
    if sign == "%":
        return code + "%"
    return f'"{sign}"{code}' if before else f'{code} "{sign}"'


def _cell_value(text):
    """Hücre metninden (değer, Excel sayı biçimi). Birimli sayılar gerçek sayı olur, birim aynen görünür."""
    if text is None:
        return None, None
    text = " ".join(clean_text(text).split())  # hücre içi satır sonları: "7.500,00⏎TL"
    number = parse_number(text)
    if number is not None:
        return number, None
    match = WITH_SIGN.fullmatch(text)
    if not match or bool(match["pre"]) == bool(match["post"]):  # işaret yok ya da iki yanda birden
        return text, None
    num, sign = match["num"], match["pre"] or match["post"]
    if sign in ("TL", "₺") and LIRA_THOUSANDS.fullmatch(num):
        value = int(num.replace(".", ""))
    else:
        value = parse_number(num)
    if value is None:  # "0532 TL" gibi başında sıfır olanlar metin kalır
        return text, None
    code = _number_format(num, value, sign, before=bool(match["pre"]))
    return (value / 100 if sign == "%" else value), code


def _write_rows(book, name, rows):
    """rows: (değer, biçim) hücreleri; ilk satır kalın başlık."""
    sheet = book.add_worksheet(name)
    formats = {}
    widths = {}
    for r, row in enumerate(rows):
        for c, (value, code) in enumerate(row):
            if value is None or value == "":
                continue
            key = (r == 0, code)
            if key not in formats:
                formats[key] = book.add_format({"bold": r == 0, **({"num_format": code} if code else {})})
            sheet.write(r, c, value, formats[key])
            longest = max(len(line) for line in str(value).splitlines() or [""])
            widths[c] = max(widths.get(c, 0), longest + (len(code) // 2 if code else 0))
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
    if tables:
        for page_number, index, rows in tables:
            cells = [[_cell_value(cell) for cell in row] for row in rows]
            _write_rows(book, f"Sayfa {page_number} - Tablo {index}", cells)
    else:
        rows = [["Sayfa", "Metin"], *[[p, line] for p, line in lines]]
        _write_rows(book, "Metin", [[(value, None) for value in row] for row in rows])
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
