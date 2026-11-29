"""Desteklenen formatlar ve hangi formatın neye dönüşebileceği (PLAN.md)."""

from pathlib import Path

# Kaynak format -> dönüştürülebileceği hedefler (arayüzde bu sırayla gösterilir).
TARGETS = {
    "pdf": ["docx", "xlsx", "pptx", "json", "jpg"],
    "json": ["csv", "xml", "pdf"],
    "csv": ["json"],
    "xml": ["json"],
    "html": ["pdf"],
    "jpg": ["png", "webp", "pdf", "docx", "ico"],
    "png": ["jpg", "pdf", "docx", "ico"],
    "webp": ["jpg", "pdf", "docx"],
    "heic": ["jpg", "pdf", "docx"],
    "ico": ["jpg"],
}

ALIASES = {"jpeg": "jpg", "htm": "html"}


def detect_format(path):
    """Dosya uzantısından formatı bulur. Desteklenmiyorsa None döner."""
    ext = Path(path).suffix.lower().lstrip(".")
    ext = ALIASES.get(ext, ext)
    return ext if ext in TARGETS else None


def common_targets(formats):
    """Seçilen tüm dosyaların ortak hedef formatları, ilk formatın sırasıyla."""
    if not formats:
        return []
    shared = set(TARGETS[formats[0]])
    for fmt in formats[1:]:
        shared &= set(TARGETS[fmt])
    return [t for t in TARGETS[formats[0]] if t in shared]
