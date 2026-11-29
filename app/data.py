"""Veri dönüşümleri (5. adım): JSON <-> CSV ve JSON <-> XML.

Kurallar:
- İç içe JSON, CSV'de noktalı sütun adlarıyla düzleşir (adres.sehir, etiketler.0); CSV'den dönerken yeniden iç içe olur.
- CSV ";" ayırıcı ve BOM'lu UTF-8 yazılır, böylece Türkçe Excel çift tıklamada doğru açar.
- XML'de liste elemanları <item>, öznitelikler JSON'da "@ad", metin "#text" olur.
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

INT = re.compile(r"-?(0|[1-9]\d*)")
# Tek ayırıcı her zaman ondalıktır: 95.5 ve 95,5 -> 95.5
DECIMAL = re.compile(r"-?(0|[1-9]\d*)[.,]\d+")
# İki ayırıcı türü varsa ilki binlik, sonuncusu ondalıktır: 1.234,56 (Türkçe) ve 1,234.56 (İngilizce)
GROUPED_TR = re.compile(r"-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?")
GROUPED_EN = re.compile(r"-?[1-9]\d{0,2}(,\d{3})+(\.\d+)?")


def parse_number(text):
    """Noktalı ya da virgüllü yazılmış sayıyı çevirir; sayı değilse None döner."""
    if INT.fullmatch(text):
        return int(text)
    if DECIMAL.fullmatch(text):
        return float(text.replace(",", "."))
    for pattern, thousands, decimal in ((GROUPED_TR, ".", ","), (GROUPED_EN, ",", ".")):
        if pattern.fullmatch(text):
            plain = text.replace(thousands, "").replace(decimal, ".")
            return float(plain) if "." in plain else int(plain)
    return None


def parse_scalar(text):
    """CSV/XML metnini JSON değerine çevirir. Başında sıfır olan değerler (telefon, kod) metin kalır."""
    if text == "":
        return None
    if text in ("true", "false"):
        return text == "true"
    number = parse_number(text)
    return text if number is None else number


def format_scalar(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def read_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------- JSON <-> CSV ----------

def _flatten(value, prefix, out):
    if isinstance(value, dict) and value:
        for key, item in value.items():
            _flatten(item, f"{prefix}.{key}" if prefix else str(key), out)
    elif isinstance(value, list) and value:
        for index, item in enumerate(value):
            _flatten(item, f"{prefix}.{index}" if prefix else str(index), out)
    else:
        out[prefix] = "" if isinstance(value, (dict, list)) else _csv_scalar(value)


def _csv_scalar(value):
    """Türkçe Excel ondalıkları virgülle tanır: 95.5 -> 95,5."""
    if isinstance(value, float):
        return str(value).replace(".", ",")
    return format_scalar(value)


def _rows(data):
    """Satırlar: liste ise elemanları; tek listeyi saran nesne ise o liste; diğer nesne tek satır."""
    if isinstance(data, dict) and len(data) == 1 and isinstance(next(iter(data.values())), list):
        data = next(iter(data.values()))
    if not isinstance(data, list):
        data = [data]
    return [row if isinstance(row, dict) else {"value": row} for row in data]


def json_to_csv(src, dst, target):
    rows = []
    for row in _rows(read_json(src)):
        flat = {}
        _flatten(row, "", flat)
        rows.append(flat)
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([row.get(column, "") for column in columns])


def _read_text(path):
    raw = Path(path).read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:  # eski Excel sürümleri Windows-1254 ile kaydeder
        return raw.decode("cp1254")


def _delimiter(text):
    """Ayırıcıyı başlık satırından bulur; veri satırlarındaki 95,5 gibi virgüller yanıltmasın diye.
    Başlıkta hiç ayırıcı yoksa dosya tek sütundur ve ';' kullanılır."""
    header = text.split("\n", 1)[0]
    counts = {sep: header.count(sep) for sep in (";", "\t", ",")}
    best = max(counts, key=counts.get)
    return best if counts[best] else ";"


def _listify(node):
    """Anahtarları 0, 1, 2... olan nesneleri listeye çevirir."""
    if not isinstance(node, dict):
        return node
    node = {key: _listify(value) for key, value in node.items()}
    if node and sorted(node) == sorted(str(i) for i in range(len(node))):
        return [node[str(i)] for i in range(len(node))]
    return node


def _unflatten(row):
    nested = {}
    for key, value in row.items():
        parts = key.split(".")
        node = nested
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = parse_scalar(value)
    return _listify(nested)


def csv_to_json(src, dst, target):
    text = _read_text(src)
    reader = csv.DictReader(text.splitlines(), delimiter=_delimiter(text))
    rows = [_unflatten({k: v or "" for k, v in row.items() if k is not None}) for row in reader]
    write_json(dst, rows)


# ---------- JSON <-> XML ----------

def _xml_name(key):
    """JSON anahtarını geçerli bir XML etiket adına çevirir (boşluk -> _, rakamla başlıyorsa başına _)."""
    name = re.sub(r"[^\w.-]", "_", str(key))
    return name if re.match(r"[^\W\d]", name) else f"_{name}"


def _build(element, value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key.startswith("@"):
                element.set(_xml_name(key[1:]), format_scalar(item))
            elif key == "#text":
                element.text = format_scalar(item)
            else:
                _build(ET.SubElement(element, _xml_name(key)), item)
    elif isinstance(value, list):
        for item in value:
            _build(ET.SubElement(element, "item"), item)
    elif value is not None:
        element.text = format_scalar(value)


def json_to_xml(src, dst, target):
    data = read_json(src)
    if isinstance(data, dict) and len(data) == 1 and not next(iter(data)).startswith(("@", "#")):
        key, data = next(iter(data.items()))
        root = ET.Element(_xml_name(key))
    else:
        root = ET.Element("root")
    _build(root, data)
    tree = ET.ElementTree(root)
    ET.indent(tree)
    tree.write(dst, encoding="utf-8", xml_declaration=True)


def _parse(element):
    result = {f"@{key}": parse_scalar(value) for key, value in element.attrib.items()}
    children = list(element)
    if not children:
        text = (element.text or "").strip()
        if not result:
            return parse_scalar(text)
        if text:
            result["#text"] = parse_scalar(text)
        return result
    if not result and all(child.tag == "item" for child in children):
        return [_parse(child) for child in children]
    repeated = {tag for tag, count in Counter(child.tag for child in children).items() if count > 1}
    for child in children:
        value = _parse(child)
        if child.tag in repeated:
            result.setdefault(child.tag, []).append(value)
        else:
            result[child.tag] = value
    return result


def xml_to_json(src, dst, target):
    root = ET.parse(src).getroot()
    write_json(dst, _parse(root) if root.tag == "root" else {root.tag: _parse(root)})
