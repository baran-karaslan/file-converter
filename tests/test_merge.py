"""7. adım: görsel -> PDF/Word, çok görseli tek dosyada birleştirme ve ilerleme bildirimi."""

import pillow_heif
import pymupdf
import pytest
from docx import Document
from docx.enum.section import WD_ORIENT
from PIL import Image

from api import Api
from convert import convert_files

pillow_heif.register_heif_opener()


def image(path, size=(600, 900), color=(200, 30, 30), mode="RGB", fmt=None):
    Image.new(mode, size, color).save(path, fmt)
    ext = path.suffix.lstrip(".")
    return {"path": str(path), "name": path.name, "format": ext}


def pdf_pages(path):
    with pymupdf.open(path) as doc:
        return [(round(p.rect.width), round(p.rect.height), len(p.get_images())) for p in doc]


# ---------- Tek görsel -> PDF / Word ----------

@pytest.mark.parametrize("ext, fmt", [("png", "PNG"), ("webp", "WEBP"), ("heic", "HEIF")])
def test_other_images_to_pdf(tmp_path, ext, fmt):
    src = image(tmp_path / f"g.{ext}", fmt=fmt)
    result = convert_files([src], "pdf", str(tmp_path / "g.pdf"))
    assert result == {"done": ["g.pdf"], "failed": []}
    assert pdf_pages(tmp_path / "g.pdf") == [(595, 842, 1)]


def test_transparent_png_keeps_transparency_in_pdf(tmp_path):
    src = image(tmp_path / "logo.png", mode="RGBA", color=(0, 0, 255, 0))
    convert_files([src], "pdf", str(tmp_path / "logo.pdf"))
    with pymupdf.open(tmp_path / "logo.pdf") as doc:
        assert doc[0].get_images()[0][1] != 0  # saydamlık maskesi (smask) var


def test_image_to_word_one_page(tmp_path):
    src = image(tmp_path / "foto.jpg", size=(900, 600))
    result = convert_files([src], "docx", str(tmp_path / "foto.docx"))
    assert result == {"done": ["foto.docx"], "failed": []}
    doc = Document(tmp_path / "foto.docx")
    assert len(doc.inline_shapes) == 1
    assert len(doc.sections) == 1
    assert doc.sections[0].orientation == WD_ORIENT.LANDSCAPE  # yatay görsel -> yatay sayfa


# ---------- Birleştirme ----------

def test_merge_images_into_one_pdf_in_list_order(tmp_path):
    files = [
        image(tmp_path / "1.jpg", size=(600, 900)),
        image(tmp_path / "2.png", size=(900, 600)),
        image(tmp_path / "3.heic", size=(600, 900), fmt="HEIF"),
    ]
    result = convert_files(files, "pdf", str(tmp_path / "album.pdf"), merge=True)
    assert result == {"done": ["album.pdf"], "failed": []}
    assert pdf_pages(tmp_path / "album.pdf") == [(595, 842, 1), (842, 595, 1), (595, 842, 1)]


def test_merge_images_into_one_word_file(tmp_path):
    files = [image(tmp_path / "1.jpg", size=(600, 900)), image(tmp_path / "2.webp", size=(900, 600), fmt="WEBP")]
    result = convert_files(files, "docx", str(tmp_path / "album.docx"), merge=True)
    assert result == {"done": ["album.docx"], "failed": []}
    doc = Document(tmp_path / "album.docx")
    assert len(doc.inline_shapes) == 2
    assert [s.orientation for s in doc.sections] == [WD_ORIENT.PORTRAIT, WD_ORIENT.LANDSCAPE]


def test_merge_skips_broken_image_and_reports_it(tmp_path):
    broken = tmp_path / "bozuk.png"
    broken.write_bytes(b"resim degil")
    files = [image(tmp_path / "1.jpg"), {"path": str(broken), "name": "bozuk.png", "format": "png"}]
    result = convert_files(files, "pdf", str(tmp_path / "album.pdf"), merge=True)
    assert result["done"] == ["album.pdf"]
    assert [(f["name"], f["reason"]) for f in result["failed"]] == [("bozuk.png", "error")]
    assert len(pdf_pages(tmp_path / "album.pdf")) == 1


def test_merge_with_no_readable_image_writes_nothing(tmp_path):
    broken = tmp_path / "bozuk.png"
    broken.write_bytes(b"resim degil")
    result = convert_files([{"path": str(broken), "name": "bozuk.png", "format": "png"}], "pdf",
                           str(tmp_path / "album.pdf"), merge=True)
    assert result["done"] == []
    assert not (tmp_path / "album.pdf").exists()


# ---------- İlerleme ----------

def test_progress_is_reported_after_each_file(tmp_path):
    files = [image(tmp_path / f"{i}.png") for i in range(3)]
    steps = []
    convert_files(files, "jpg", str(tmp_path), on_progress=lambda done, total: steps.append((done, total)))
    assert steps == [(1, 3), (2, 3), (3, 3)]


def test_progress_is_reported_while_merging(tmp_path):
    files = [image(tmp_path / f"{i}.png") for i in range(3)]
    steps = []
    convert_files(files, "pdf", str(tmp_path / "a.pdf"), merge=True,
                  on_progress=lambda done, total: steps.append((done, total)))
    assert steps == [(1, 3), (2, 3), (3, 3)]


# ---------- Kaydetme penceresi ----------

class FakeWindow:
    def __init__(self):
        self.calls = []

    def create_file_dialog(self, kind, **options):
        self.calls.append((kind, options))
        return "C:/secilen"


def test_merge_asks_for_one_file_named_after_first_image():
    api = Api()
    api._window = FakeWindow()
    api.choose_save_location(["tatil.jpg", "deniz.png"], "pdf", True)
    kind, options = api._window.calls[0]
    assert kind == __import__("webview").FileDialog.SAVE
    assert options["save_filename"] == "tatil.pdf"


def test_many_files_without_merge_ask_for_folder():
    api = Api()
    api._window = FakeWindow()
    api.choose_save_location(["tatil.jpg", "deniz.png"], "pdf", False)
    assert api._window.calls[0][0] == __import__("webview").FileDialog.FOLDER
