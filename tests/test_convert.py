import pillow_heif
import pytest
from PIL import Image

from convert import convert_files, output_path, unique_path


def make_image(path, fmt, size=(40, 20), color=(200, 30, 30), mode="RGB", **save):
    Image.new(mode, size, color).save(path, fmt, **save)
    return {"path": str(path), "name": path.name, "format": path.suffix.lstrip(".").lower().replace("jpeg", "jpg")}


# ---------- Çıktı adları ----------

def test_unique_path_adds_number_when_file_exists(tmp_path):
    (tmp_path / "foto.jpg").write_bytes(b"x")
    (tmp_path / "foto (1).jpg").write_bytes(b"x")
    assert unique_path(tmp_path / "foto.jpg") == tmp_path / "foto (2).jpg"
    assert unique_path(tmp_path / "yeni.jpg") == tmp_path / "yeni.jpg"


def test_output_path_single_file_uses_chosen_path(tmp_path):
    chosen = tmp_path / "secilen-ad.jpg"
    assert output_path("C:/a/foto.png", "jpg", str(chosen), single=True) == chosen


def test_output_path_many_files_go_into_folder(tmp_path):
    assert output_path("C:/a/foto.png", "jpg", str(tmp_path), single=False) == tmp_path / "foto.jpg"


# ---------- Görsel dönüşümleri ----------

@pytest.mark.parametrize(
    "src_fmt, ext, target, pil_fmt",
    [
        ("PNG", "png", "jpg", "JPEG"),
        ("WEBP", "webp", "jpg", "JPEG"),
        ("JPEG", "jpg", "png", "PNG"),
        ("JPEG", "jpg", "webp", "WEBP"),
    ],
)
def test_basic_image_conversions(tmp_path, src_fmt, ext, target, pil_fmt):
    src = make_image(tmp_path / f"resim.{ext}", src_fmt)
    out = tmp_path / "out"
    out.mkdir()

    result = convert_files([src], target, str(out / f"resim.{target}"))

    assert result == {"done": [f"resim.{target}"], "failed": []}
    with Image.open(out / f"resim.{target}") as img:
        assert img.format == pil_fmt
        assert img.size == (40, 20)


def test_transparent_png_becomes_white_in_jpg(tmp_path):
    src = make_image(tmp_path / "logo.png", "PNG", mode="RGBA", color=(0, 0, 0, 0))
    convert_files([src], "jpg", str(tmp_path / "logo.jpg"))
    with Image.open(tmp_path / "logo.jpg") as img:
        r, g, b = img.getpixel((5, 5))
        assert min(r, g, b) > 245  # siyah değil, beyaz


def test_phone_photo_rotation_is_applied(tmp_path):
    exif = Image.Exif()
    exif[0x0112] = 6  # "90 derece döndürerek göster"
    src = make_image(tmp_path / "telefon.jpg", "JPEG", size=(40, 20), exif=exif)
    convert_files([src], "png", str(tmp_path / "telefon.png"))
    with Image.open(tmp_path / "telefon.png") as img:
        assert img.size == (20, 40)


def test_heic_to_jpg(tmp_path):
    pillow_heif.register_heif_opener()
    src = make_image(tmp_path / "iphone.heic", "HEIF", size=(64, 48))
    convert_files([src], "jpg", str(tmp_path / "iphone.jpg"))
    with Image.open(tmp_path / "iphone.jpg") as img:
        assert img.format == "JPEG"
        assert img.size == (64, 48)


def test_ico_to_jpg_uses_largest_size(tmp_path):
    src = make_image(tmp_path / "simge.ico", "ICO", size=(256, 256), sizes=[(16, 16), (48, 48), (256, 256)])
    convert_files([src], "jpg", str(tmp_path / "simge.jpg"))
    with Image.open(tmp_path / "simge.jpg") as img:
        assert img.size == (256, 256)


def ico_sizes(path):
    with Image.open(path) as img:
        return sorted(img.ico.sizes())


def test_jpg_to_ico_contains_all_standard_sizes(tmp_path):
    src = make_image(tmp_path / "logo.jpg", "JPEG", size=(1000, 1000))
    convert_files([src], "ico", str(tmp_path / "logo.ico"))
    assert ico_sizes(tmp_path / "logo.ico") == [(s, s) for s in (16, 24, 32, 48, 64, 128, 256)]


def test_wide_png_to_ico_is_square_and_keeps_transparency(tmp_path):
    src = make_image(tmp_path / "logo.png", "PNG", size=(400, 200), color=(0, 0, 255, 255), mode="RGBA")
    convert_files([src], "ico", str(tmp_path / "logo.ico"))
    with Image.open(tmp_path / "logo.ico") as img:
        assert img.size == (256, 256)  # görsel bozulmadan ortalanır, kenarlar saydam
        img = img.convert("RGBA")
        assert img.getpixel((128, 10))[3] == 0
        assert img.getpixel((128, 128)) == (0, 0, 255, 255)


def test_small_image_to_ico_is_not_enlarged(tmp_path):
    src = make_image(tmp_path / "kucuk.png", "PNG", size=(40, 40))
    convert_files([src], "ico", str(tmp_path / "kucuk.ico"))
    assert ico_sizes(tmp_path / "kucuk.ico") == [(16, 16), (24, 24), (32, 32)]


def test_single_file_respects_overwrite_confirmed_in_save_dialog(tmp_path):
    # "Farklı Kaydet" penceresi var olan dosya için zaten onay ister; onaylandıysa üzerine yazılır.
    src = make_image(tmp_path / "foto.png", "PNG")
    chosen = tmp_path / "foto.jpg"
    chosen.write_bytes(b"eski")
    assert convert_files([src], "jpg", str(chosen)) == {"done": ["foto.jpg"], "failed": []}
    with Image.open(chosen) as img:
        assert img.format == "JPEG"


# ---------- Çoklu dosya ve hatalar ----------

def test_many_files_go_into_folder_without_overwriting(tmp_path):
    a = make_image(tmp_path / "a.png", "PNG")
    b = make_image(tmp_path / "b.webp", "WEBP")
    out = tmp_path / "out"
    out.mkdir()
    (out / "a.jpg").write_bytes(b"eski")

    result = convert_files([a, b], "jpg", str(out))

    assert result == {"done": ["a (1).jpg", "b.jpg"], "failed": []}
    assert (out / "a.jpg").read_bytes() == b"eski"


def test_broken_file_is_reported_and_others_continue(tmp_path):
    bad = tmp_path / "bozuk.png"
    bad.write_bytes(b"bu bir resim degil")
    good = make_image(tmp_path / "iyi.png", "PNG")
    out = tmp_path / "out"
    out.mkdir()

    result = convert_files([{"path": str(bad), "name": "bozuk.png", "format": "png"}, good], "jpg", str(out))

    assert result["done"] == ["iyi.jpg"]
    assert [f["name"] for f in result["failed"]] == ["bozuk.png"]
    assert result["failed"][0]["reason"] == "error"
    assert not (out / "bozuk.jpg").exists()


def test_failure_reason_is_written_to_error_output(tmp_path, capsys):
    bad = tmp_path / "bozuk.png"
    bad.write_bytes(b"bu bir resim degil")
    convert_files([{"path": str(bad), "name": "bozuk.png", "format": "png"}], "jpg", str(tmp_path / "x.jpg"))
    err = capsys.readouterr().err
    assert "Dönüştürülemedi: bozuk.png -> jpg" in err
    assert "UnidentifiedImageError" in err  # asıl sebep (traceback) de yazılır


def test_conversion_not_added_yet_is_reported(tmp_path):
    # Plandaki her dönüşüm artık var; planda olmayan bir eşleşme "henüz eklenmedi" döner.
    src = {"path": str(tmp_path / "x.pdf"), "name": "x.pdf", "format": "pdf"}
    result = convert_files([src], "png", str(tmp_path / "x.png"))
    assert result == {"done": [], "failed": [{"name": "x.pdf", "reason": "not_ready", "detail": ""}]}
