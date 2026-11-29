from formats import TARGETS, common_targets, detect_format


def test_detects_format_from_extension_case_insensitively():
    assert detect_format("C:/belgeler/Teklif.PDF") == "pdf"
    assert detect_format("foto.heic") == "heic"


def test_jpeg_and_htm_are_aliases():
    assert detect_format("a.jpeg") == "jpg"
    assert detect_format("b.htm") == "html"


def test_unsupported_or_missing_extension_returns_none():
    assert detect_format("rapor.docx") is None
    assert detect_format("README") is None


def test_targets_match_the_plan():
    assert TARGETS["pdf"] == ["docx", "xlsx", "pptx", "json", "jpg"]
    assert TARGETS["json"] == ["csv", "xml", "pdf"]
    assert TARGETS["csv"] == ["json"]
    assert TARGETS["xml"] == ["json"]
    assert TARGETS["html"] == ["pdf"]
    assert TARGETS["jpg"] == ["png", "webp", "pdf", "docx", "ico"]
    assert TARGETS["png"] == ["jpg", "pdf", "docx", "ico"]
    for source in ("webp", "heic"):
        assert TARGETS[source] == ["jpg", "pdf", "docx"]
    assert TARGETS["ico"] == ["jpg"]


def test_common_targets_of_same_format():
    assert common_targets(["pdf", "pdf"]) == ["docx", "xlsx", "pptx", "json", "jpg"]


def test_common_targets_keep_order_of_first_format():
    # PNG ve HEIC ortak hedefleri, PNG'nin sırasıyla (ICO sadece PNG'de)
    assert common_targets(["png", "heic"]) == ["jpg", "pdf", "docx"]


def test_common_targets_empty_when_nothing_shared():
    assert common_targets(["csv", "png"]) == []
    assert common_targets([]) == []
