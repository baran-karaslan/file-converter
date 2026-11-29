import json

import pytest

from convert import convert_files


def source(path, text, encoding="utf-8"):
    path.write_text(text, encoding=encoding)
    return {"path": str(path), "name": path.name, "format": path.suffix.lstrip(".")}


def convert_one(tmp_path, name, text, target, encoding="utf-8"):
    src = source(tmp_path / name, text, encoding)
    dst = tmp_path / f"cikti.{target}"
    result = convert_files([src], target, str(dst))
    assert result["failed"] == []
    return dst


def read_csv_lines(path):
    return path.read_text(encoding="utf-8-sig").splitlines()


# ---------- JSON -> CSV ----------

def test_json_list_to_csv_uses_semicolon_and_bom(tmp_path):
    dst = convert_one(tmp_path, "a.json", '[{"ad": "Şule", "yas": 30}, {"ad": "Ali", "yas": 25}]', "csv")
    assert dst.read_bytes().startswith(b"\xef\xbb\xbf")  # Excel Türkçe harfleri doğru okusun
    assert read_csv_lines(dst) == ["ad;yas", "Şule;30", "Ali;25"]


def test_decimals_are_written_with_comma_for_turkish_excel(tmp_path):
    dst = convert_one(tmp_path, "a.json", '[{"fiyat": 95.5, "adet": 3, "kod": "1.2"}]', "csv")
    assert read_csv_lines(dst) == ["fiyat;adet;kod", "95,5;3;1.2"]  # metin olan "1.2" değişmez


def test_nested_json_is_flattened_with_dots(tmp_path):
    data = [{"ad": "Ali", "adres": {"sehir": "İzmir"}, "etiketler": ["a", "b"], "aktif": True, "not": None}]
    dst = convert_one(tmp_path, "a.json", json.dumps(data), "csv")
    assert read_csv_lines(dst) == ["ad;adres.sehir;etiketler.0;etiketler.1;aktif;not", "Ali;İzmir;a;b;true;"]


def test_columns_are_union_in_order_of_appearance(tmp_path):
    dst = convert_one(tmp_path, "a.json", '[{"a": 1}, {"b": 2, "a": 3}]', "csv")
    assert read_csv_lines(dst) == ["a;b", "1;", "3;2"]


def test_single_object_becomes_one_row(tmp_path):
    dst = convert_one(tmp_path, "a.json", '{"ad": "Ali", "yas": 25}', "csv")
    assert read_csv_lines(dst) == ["ad;yas", "Ali;25"]


def test_object_wrapping_one_list_uses_that_list(tmp_path):
    dst = convert_one(tmp_path, "a.json", '{"kullanicilar": [{"ad": "Ali"}, {"ad": "Ece"}]}', "csv")
    assert read_csv_lines(dst) == ["ad", "Ali", "Ece"]


def test_broken_json_is_reported(tmp_path):
    src = source(tmp_path / "bozuk.json", "{ad: ")
    result = convert_files([src], "csv", str(tmp_path / "x.csv"))
    assert result["failed"][0]["reason"] == "error"
    assert not (tmp_path / "x.csv").exists()


# ---------- CSV -> JSON ----------

@pytest.mark.parametrize("sep", [",", ";", "\t"])
def test_csv_delimiter_is_detected(tmp_path, sep):
    dst = convert_one(tmp_path, "a.csv", f"ad{sep}yas\nAli{sep}25\n", "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == [{"ad": "Ali", "yas": 25}]


def test_csv_values_get_types_but_leading_zero_stays_text(tmp_path):
    text = "tel;fiyat;adet;aktif;bos\n05321234567;12.5;3;true;\n"
    dst = convert_one(tmp_path, "a.csv", text, "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == [
        {"tel": "05321234567", "fiyat": 12.5, "adet": 3, "aktif": True, "bos": None}
    ]


@pytest.mark.parametrize(
    "cell, value",
    [
        ("95.5", 95.5),  # noktalı ondalık (İngilizce Excel, programlar)
        ("95,5", 95.5),  # virgüllü ondalık (Türkçe Excel)
        ("-0,75", -0.75),
        ("1.234,56", 1234.56),  # Türkçe binlik ayırıcı
        ("1,234.56", 1234.56),  # İngilizce binlik ayırıcı
        ("1.234.567", 1234567),
        ("1,234,567", 1234567),
        ("1.2.3", "1.2.3"),  # sürüm numarası gibi değerler metin kalır
        ("12,5 TL", "12,5 TL"),
        ("0,5", 0.5),
        ("00,5", "00,5"),
    ],
)
def test_csv_number_styles_are_recognized(tmp_path, cell, value):
    dst = convert_one(tmp_path, "a.csv", f'deger\n"{cell}"\n', "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == [{"deger": value}]


def test_single_column_with_comma_decimals_round_trips(tmp_path):
    csv_file = convert_one(tmp_path, "a.json", '[{"fiyat": 95.5}, {"fiyat": 10.25}]', "csv")
    back = tmp_path / "geri.json"
    convert_files([{"path": str(csv_file), "name": csv_file.name, "format": "csv"}], "json", str(back))
    assert json.loads(back.read_text(encoding="utf-8")) == [{"fiyat": 95.5}, {"fiyat": 10.25}]


def test_semicolon_file_with_comma_decimals_in_every_row(tmp_path):
    dst = convert_one(tmp_path, "a.csv", "ad;fiyat\nA;95,5\nB;10,25\n", "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == [{"ad": "A", "fiyat": 95.5}, {"ad": "B", "fiyat": 10.25}]


def test_dotted_columns_become_nested(tmp_path):
    dst = convert_one(tmp_path, "a.csv", "ad;adres.sehir;etiketler.0;etiketler.1\nAli;İzmir;a;b\n", "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == [
        {"ad": "Ali", "adres": {"sehir": "İzmir"}, "etiketler": ["a", "b"]}
    ]


def test_excel_turkish_csv_is_read(tmp_path):
    # Eski Excel sürümleri CSV'yi Windows-1254 ile kaydeder.
    dst = convert_one(tmp_path, "a.csv", "şehir;ülke\nİzmir;Türkiye\n", "json", encoding="cp1254")
    assert json.loads(dst.read_text(encoding="utf-8")) == [{"şehir": "İzmir", "ülke": "Türkiye"}]


def test_json_csv_json_round_trip(tmp_path):
    data = [{"ad": "Şule", "adres": {"sehir": "İzmir", "kod": 35}, "etiketler": ["x", "y"], "aktif": False}]
    csv_file = convert_one(tmp_path, "a.json", json.dumps(data), "csv")
    back = tmp_path / "geri.json"
    convert_files([{"path": str(csv_file), "name": csv_file.name, "format": "csv"}], "json", str(back))
    assert json.loads(back.read_text(encoding="utf-8")) == data


# ---------- JSON <-> XML ----------

def test_json_to_xml(tmp_path):
    data = {"menu": {"ad": "Lokanta", "yemekler": [{"ad": "Çorba", "fiyat": 50}, {"ad": "Pide", "fiyat": 120}]}}
    dst = convert_one(tmp_path, "a.json", json.dumps(data), "xml")
    text = dst.read_text(encoding="utf-8")
    assert text.startswith("<?xml")
    assert "<menu>" in text and "<yemekler>" in text and "<item>" in text and "<ad>Çorba</ad>" in text


def test_json_list_gets_root_element(tmp_path):
    dst = convert_one(tmp_path, "a.json", '[1, 2]', "xml")
    assert "<root>" in dst.read_text(encoding="utf-8")


def test_invalid_xml_names_are_fixed(tmp_path):
    dst = convert_one(tmp_path, "a.json", '{"ad soyad": "Ali", "2024": 5}', "xml")
    text = dst.read_text(encoding="utf-8")
    assert "<ad_soyad>Ali</ad_soyad>" in text and "<_2024>5</_2024>" in text


def test_xml_to_json_with_attributes_and_repeats(tmp_path):
    xml = '<katalog><kitap id="1"><ad>Sefiller</ad></kitap><kitap id="2"><ad>Nutuk</ad></kitap></katalog>'
    dst = convert_one(tmp_path, "a.xml", xml, "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == {
        "katalog": {"kitap": [{"@id": 1, "ad": "Sefiller"}, {"@id": 2, "ad": "Nutuk"}]}
    }


def test_xml_text_with_attribute(tmp_path):
    dst = convert_one(tmp_path, "a.xml", '<fiyat para="TL">120</fiyat>', "json")
    assert json.loads(dst.read_text(encoding="utf-8")) == {"fiyat": {"@para": "TL", "#text": 120}}


def test_json_xml_json_round_trip(tmp_path):
    data = {"menu": {"ad": "Lokanta", "acik": True, "yemekler": [{"ad": "Çorba", "fiyat": 50}, {"ad": "Pide", "fiyat": 12.5}]}}
    xml_file = convert_one(tmp_path, "a.json", json.dumps(data), "xml")
    back = tmp_path / "geri.json"
    convert_files([{"path": str(xml_file), "name": xml_file.name, "format": "xml"}], "json", str(back))
    assert json.loads(back.read_text(encoding="utf-8")) == data


def test_broken_xml_is_reported(tmp_path):
    src = source(tmp_path / "bozuk.xml", "<a><b></a>")
    result = convert_files([src], "json", str(tmp_path / "x.json"))
    assert result["failed"][0]["reason"] == "error"
