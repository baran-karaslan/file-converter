"""PDF ve HTML dönüşümleri (6. adım).

- JPG -> PDF: görsel, yönüne uygun (dik/yatay) A4 sayfaya sığdırılır.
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
from PIL import Image, ImageOps

A4 = (595, 842)  # punto
MARGIN = 28  # yaklaşık 1 cm
DPI = 200
EXIF_ORIENTATION = 0x0112


# ---------- JPG -> PDF ----------

def _jpeg_bytes(src):
    """Görselin JPEG baytları; telefon fotoğrafı döndürülmüşse önce düzeltilir. Döndürme yoksa kalite kaybı olmaz."""
    with Image.open(src) as img:
        if img.getexif().get(EXIF_ORIENTATION, 1) == 1:
            return Path(src).read_bytes(), img.size
        img = ImageOps.exif_transpose(img).convert("RGB")
        buffer = io.BytesIO()
        img.save(buffer, "JPEG", quality=95)
        return buffer.getvalue(), img.size


def jpg_to_pdf(src, dst, target):
    data, (width, height) = _jpeg_bytes(src)
    page_w, page_h = (A4[1], A4[0]) if width > height else A4
    with pymupdf.open() as doc:
        page = doc.new_page(width=page_w, height=page_h)
        box = pymupdf.Rect(MARGIN, MARGIN, page_w - MARGIN, page_h - MARGIN)
        page.insert_image(box, stream=data, keep_proportion=True)
        doc.save(dst, deflate=True)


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

def pdf_to_json(src, dst, target):
    with pymupdf.open(src) as doc:
        pages = [
            {
                "page": number,
                # PDF'lerde sık görülen bölünmez boşluk (\xa0) normal boşluğa çevrilir.
                "text": page.get_text().replace("\xa0", " ").strip(),
                "tables": [table.extract() for table in page.find_tables().tables],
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
        subprocess.run(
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
        raise RuntimeError("Edge PDF oluşturamadı")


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
