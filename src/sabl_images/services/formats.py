from pathlib import Path

from PIL import Image
from PySide6.QtGui import QImageReader

RAW_EXTENSIONS = frozenset({
    ".3fr", ".ari", ".arw", ".bay", ".cap", ".cr2", ".cr3", ".crw",
    ".dcr", ".dng", ".erf", ".fff", ".iiq", ".k25", ".kdc", ".mef",
    ".mos", ".mrw", ".nef", ".nrw", ".orf", ".pef", ".raf", ".raw",
    ".rw2", ".rwl", ".sr2", ".srf", ".srw", ".x3f",
})
VECTOR_EXTENSIONS = frozenset({".svg", ".svgz"})


def supported_extensions() -> frozenset[str]:
    Image.init()
    pillow_formats = {
        ext.lower()
        for ext, format_name in Image.registered_extensions().items()
        if format_name in Image.OPEN
    }
    qt_formats = {
        "." + bytes(item.data()).decode("ascii", errors="ignore").lower()
        for item in QImageReader.supportedImageFormats()
    }
    return frozenset(pillow_formats | qt_formats | RAW_EXTENSIONS | VECTOR_EXTENSIONS)


def is_candidate(path: Path, extensions: frozenset[str] | None = None) -> bool:
    formats = extensions if extensions is not None else supported_extensions()
    return path.is_file() and path.suffix.lower() in formats
