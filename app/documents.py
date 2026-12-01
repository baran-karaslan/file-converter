"""PDF, Word ve HTML dönüşümleri (6. ve 7. adım).

- Görsel (JPG/PNG/WEBP/HEIC) -> PDF ya da Word: her görsel yönüne uygun (dik/yatay) A4 sayfaya sığdırılır.
  Birleştirmede görseller listedeki sırayla tek dosyada ardışık sayfalar olur.
- PDF -> JPG: her sayfa 200 DPI JPG olur; çok sayfada adlar ad-1.jpg, ad-2.jpg...
- PDF -> JSON: sayfa sayfa metin ve bulunan tablolar.
- HTML -> PDF ve JSON -> PDF: bilgisayardaki Microsoft Edge'in "PDF olarak yazdır" özelliğiyle, görünmeden.
"""

import html
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Emu, Pt
from PIL import Image, ImageOps

A4 = (595, 842)  # punto
MARGIN = 28  # yaklaşık 1 cm
DPI = 200
EXIF_ORIENTATION = 0x0112


# ---------- Görsel -> PDF / Word (tek görsel ya da birleştirme) ----------

def _page_image(src):
    """Sayfaya konacak görsel baytları ve boyutu. Telefon fotoğrafının yönü düzeltilir.
    Döndürülmemiş JPG olduğu gibi kullanılır (kalite kaybı yok); PNG ve saydam görseller PNG kalır."""
    with Image.open(src) as img:
        fmt = img.format
        if fmt == "JPEG" and img.getexif().get(EXIF_ORIENTATION, 1) == 1:
            return Path(src).read_bytes(), img.size
        transparent = "A" in img.getbands() or "transparency" in img.info
        img = ImageOps.exif_transpose(img)
        buffer = io.BytesIO()
        if fmt == "PNG" or transparent:
            img.convert("RGBA" if transparent else "RGB").save(buffer, "PNG")
        else:
            img.convert("RGB").save(buffer, "JPEG", quality=95)
        return buffer.getvalue(), img.size


def _a4_for(size):
    """Görselin yönüne uygun A4 sayfa boyutu (punto): dik görsel dik, yatay görsel yatay."""
    width, height = size
    return (A4[1], A4[0]) if width > height else A4


def _collect_pages(sources, add_page, on_progress):
    """Her görseli sırayla add_page'e verir; okunamayanları atlar. (eklenen sayısı, [(sıra, hata)]) döner."""
    added, failures = 0, []
    for index, src in enumerate(sources):
        try:
            add_page(*_page_image(src))
            added += 1
        except Exception as exc:  # bozuk görsel diğerlerini durdurmaz
            failures.append((index, exc))
        if on_progress:
            on_progress(index + 1, len(sources))
    return added, failures


def images_to_pdf(sources, dst, on_progress=None):
    """Görselleri sırayla, her biri kendi A4 sayfasında tek PDF'e koyar. Hiçbiri okunamazsa dosya yazılmaz."""
    with pymupdf.open() as doc:
        def add_page(data, size):
            page_w, page_h = _a4_for(size)
            page = doc.new_page(width=page_w, height=page_h)
            box = pymupdf.Rect(MARGIN, MARGIN, page_w - MARGIN, page_h - MARGIN)
            page.insert_image(box, stream=data, keep_proportion=True)

        added, failures = _collect_pages(sources, add_page, on_progress)
        if added:
            doc.save(dst, deflate=True)
    return failures


def images_to_docx(sources, dst, on_progress=None):
    """Görselleri sırayla, her biri ayrı sayfada (yönüne uygun A4 bölüm) tek Word dosyasına koyar."""
    document = Document()

    def add_page(data, size):
        section = document.sections[0] if not document.inline_shapes else document.add_section(WD_SECTION.NEW_PAGE)
        page_w, page_h = _a4_for(size)
        section.orientation = WD_ORIENT.LANDSCAPE if page_w > page_h else WD_ORIENT.PORTRAIT
        section.page_width, section.page_height = Pt(page_w), Pt(page_h)
        for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(section, side, Pt(MARGIN))
        # Yükseklikte biraz pay: satır aralığı yüzünden görsel bir sonraki sayfaya taşmasın.
        box_w, box_h = Pt(page_w - 2 * MARGIN), Pt(page_h - 2 * MARGIN - 20)
        scale = min(box_w / size[0], box_h / size[1])
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = 0
        paragraph.add_run().add_picture(io.BytesIO(data), width=Emu(int(size[0] * scale)))

    added, failures = _collect_pages(sources, add_page, on_progress)
    if added:
        document.save(dst)
    return failures


def _single(merge_function):
    """Tek görsel dönüşümü: birleştirmenin tek görselli hali; hata varsa yükseltir."""
    def convert(src, dst, target):
        failures = merge_function([src], dst)
        if failures:
            raise failures[0][1]
    return convert


image_to_pdf = _single(images_to_pdf)
image_to_docx = _single(images_to_docx)


# ---------- PDF -> JPG ----------

def _page_path(dst, number):
    from convert import unique_path  # döngüsel içe aktarmayı önlemek için burada

    return unique_path(dst.with_name(f"{dst.stem}-{number}{dst.suffix}"))


def pdf_to_jpg(src, dst, target):
    dst = Path(dst)
    written = []
    try:
        with pymupdf.open(src) as doc:
            single = doc.page_count == 1
            for number, page in enumerate(doc, start=1):
                pix = page.get_pixmap(dpi=DPI, alpha=False)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                path = dst if single else _page_path(dst, number)
                img.save(path, "JPEG", quality=92)
                written.append(path)
    except Exception:
        for path in written:  # yarım kalan sayfa görsellerini bırakma
            path.unlink(missing_ok=True)
        raise
    return written


# ---------- PDF -> JSON ----------

def clean_text(text):
    """PDF'ten okunan metinde sık görülen bölünmez boşluğu (\\xa0) boşluğa, yumuşak tireyi (\\xad) tireye çevirir."""
    return None if text is None else text.replace("\xa0", " ").replace("\xad", "-")


def pdf_to_json(src, dst, target):
    with pymupdf.open(src) as doc:
        pages = [
            {
                "page": number,
                "text": clean_text(page.get_text()).strip(),
                "tables": [[[clean_text(cell) for cell in row] for row in table.extract()]
                           for table in page.find_tables().tables],
            }
            for number, page in enumerate(doc, start=1)
        ]
    data = {"file": Path(src).name, "page_count": len(pages), "pages": pages}
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------- HTML -> PDF (Edge) ----------

EDGE_PATHS = [
    Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
    Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Microsoft/Edge/Application/msedge.exe",
]


def find_edge():
    for path in EDGE_PATHS:
        if path.exists():
            return str(path)
    return shutil.which("msedge")


def print_to_pdf(html_path, dst):
    """Edge'i görünmeden açıp sayfayı PDF olarak yazdırır. Üst/alt bilgi (adres, tarih) basılmaz."""
    edge = find_edge()
    if edge is None:
        raise RuntimeError("Microsoft Edge bulunamadı")
    dst = Path(dst)
    dst.unlink(missing_ok=True)
    # Ayrı profil: açık olan Edge pencerelerine karışmaz.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        result = subprocess.run(
            [
                edge,
                "--headless",
                "--disable-gpu",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-extensions",
                f"--user-data-dir={profile}",
                "--no-pdf-header-footer",
                f"--print-to-pdf={dst}",
                Path(html_path).resolve().as_uri(),
            ],
            capture_output=True,
            timeout=120,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    if not dst.exists() or dst.stat().st_size == 0:
        detail = result.stderr.decode(errors="replace").strip()[-800:]
        raise RuntimeError(f"Edge PDF oluşturamadı (çıkış kodu {result.returncode}): {detail}")


def _with_a4_default(raw, folder):
    """HTML'in başına varsayılan A4 sayfa kuralı ve asıl klasörü gösteren <base> ekler.
    Kural en başta olduğu için sayfanın kendi @page ayarı varsa o geçerli olur.
    Bayt düzeyinde eklenir; dosyanın karakter kodlaması (ör. windows-1254) bozulmaz."""
    base = html.escape(Path(folder).resolve().as_uri() + "/")
    extra = f'<base href="{base}"><style>@page {{ size: A4; }}</style>'.encode("ascii")
    for tag in (rb"<head\b[^>]*>", rb"<html\b[^>]*>", rb"<!doctype[^>]*>"):
        match = re.search(tag, raw, re.IGNORECASE)
        if match:
            return raw[: match.end()] + extra + raw[match.end():]
    return extra + raw


def html_to_pdf(src, dst, target):
    src = Path(src)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copy = Path(folder) / "sayfa.html"
        copy.write_bytes(_with_a4_default(src.read_bytes(), src.parent))
        print_to_pdf(copy, dst)


# ---------- JSON -> PDF ----------

REPORT_CSS = """
@page { size: A4; margin: 16mm 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; color: #1c1917; line-height: 1.45; }
h1 { font-size: 18pt; margin: 0 0 2pt; color: #7b2d3b; }
.sub { color: #6b6461; margin: 0 0 14pt; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; margin: 2pt 0; }
th, td { border: 1px solid #ddd6d3; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #f6f1ef; font-weight: 600; }
table.kv > tbody > tr > th { width: 28%; }
table.rows > thead th { background: #7b2d3b; color: #fff; border-color: #7b2d3b; }
tr { page-break-inside: avoid; }
ul { margin: 0; padding-left: 16pt; }
.muted { color: #8a8380; }
"""


def _render(value):
    if isinstance(value, dict):
        if not value:
            return '<span class="muted">{}</span>'
        rows = "".join(f"<tr><th>{html.escape(str(k))}</th><td>{_render(v)}</td></tr>" for k, v in value.items())
        return f'<table class="kv"><tbody>{rows}</tbody></table>'
    if isinstance(value, list):
        if not value:
            return '<span class="muted">[]</span>'
        if all(isinstance(item, dict) for item in value):
            columns = list(dict.fromkeys(key for item in value for key in item))
            head = "".join(f"<th>{html.escape(str(c))}</th>" for c in columns)
            body = "".join(
                "<tr>" + "".join(f"<td>{_render(item[c]) if c in item else ''}</td>" for c in columns) + "</tr>"
                for item in value
            )
            return f'<table class="rows"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'
        return "<ul>" + "".join(f"<li>{_render(item)}</li>" for item in value) + "</ul>"
    if value is None:
        return '<span class="muted">null</span>'
    if isinstance(value, bool):
        return "true" if value else "false"
    return html.escape(str(value))


def json_to_pdf(src, dst, target):
    with open(src, encoding="utf-8-sig") as f:
        data = json.load(f)
    page = (
        '<!doctype html><html><head><meta charset="utf-8">'
        f"<style>{REPORT_CSS}</style></head><body>"
        f'<h1>{html.escape(Path(src).name)}</h1><p class="sub">JSON</p>{_render(data)}</body></html>'
    )
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        report = Path(folder) / "rapor.html"
        report.write_text(page, encoding="utf-8")
        print_to_pdf(report, dst)
