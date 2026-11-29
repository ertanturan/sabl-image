from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QThread
from PySide6.QtGui import QImage

from sabl_images.services.images import ImageDocument, ImageLoader
from sabl_images.services.library import FolderLibrary


@dataclass
class LoadedImage:
    document: ImageDocument
    frame: QImage
    library: FolderLibrary
    signature: tuple[int, int]

    def close(self) -> None:
        self.document.close()


def file_signature(path: Path) -> tuple[int, int]:
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_size


def load_image(loader: ImageLoader, path: Path) -> LoadedImage:
    signature = file_signature(path)
    document = loader.open(path)
    try:
        frame = document.render_frame()
        library = FolderLibrary(document.info.path)
        return LoadedImage(document, frame, library, signature)
    except Exception:
        document.close()
        raise


class ImageLoadThread(QThread):
    def __init__(self, loader: ImageLoader, path: Path, preload: bool = False) -> None:
        super().__init__()
        self.loader = loader
        self.path = path
        self.preload = preload
        self.result: LoadedImage | None = None
        self.error: str | None = None

    def run(self) -> None:
        try:
            self.result = load_image(self.loader, self.path)
        except Exception as error:
            self.error = str(error)
