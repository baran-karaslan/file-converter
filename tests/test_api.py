from api import describe_files


def test_describe_files_splits_supported_and_rejected(tmp_path):
    pdf = tmp_path / "Teklif.PDF"
    pdf.write_bytes(b"x" * 2048)
    photo = tmp_path / "foto.jpeg"
    photo.write_bytes(b"y" * 10)
    doc = tmp_path / "not.docx"
    doc.write_bytes(b"z")

    result = describe_files([str(pdf), str(photo), str(doc)])

    assert result["files"] == [
        {"path": str(pdf), "name": "Teklif.PDF", "format": "pdf", "size": 2048},
        {"path": str(photo), "name": "foto.jpeg", "format": "jpg", "size": 10},
    ]
    assert result["rejected"] == ["not.docx"]


def test_describe_files_skips_folders_and_missing_paths(tmp_path):
    folder = tmp_path / "klasor.pdf"
    folder.mkdir()
    result = describe_files([str(folder), str(tmp_path / "yok.pdf")])
    assert result == {"files": [], "rejected": ["klasor.pdf", "yok.pdf"]}
