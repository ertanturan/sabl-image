import gzip
import importlib
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError
from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QColorSpace, QImage, QImageReader, QPainter
from PySide6.QtSvg import QSvgRenderer

from sabl_images.services.formats import RAW_EXTENSIONS, VECTOR_EXTENSIONS

from sabl_images.services.metadata import display_rgba, image_metadata

MAX_PIXELS = 100_000_000
MAX_SVG_BYTES = 16 * 1024 * 1024
ANIMATED_FORMATS = frozenset({"GIF", "WEBP", "PNG", "AVIF", "HEIF", "JXL"})


class ImageLoadError(Exception):
    pass


@dataclass(frozen=True)
class ImageInfo:
    path: Path
    format_name: str
    width: int
    height: int
    frame_count: int
    animated: bool
    file_bytes: int
    metadata: tuple[tuple[str, str], ...] = ()


class ImageDocument:
    def __init__(self, info: ImageInfo, image: Image.Image | QImage) -> None:
        self.info = info
        self._image = image

    def render_frame(self, index: int = 0) -> QImage:
        if index < 0 or index >= self.info.frame_count:
            raise IndexError("Image frame is out of range.")
        if isinstance(self._image, QImage):
            return self._image.copy()
        self._image.seek(index)
        frame = ImageOps.exif_transpose(self._image.copy())
        if frame.width * frame.height > MAX_PIXELS:
            raise ImageLoadError("Image frame exceeds the 100-megapixel safety limit.")
        rgba = display_rgba(frame)
        buffer = rgba.tobytes()
        image = QImage(
            buffer, rgba.width, rgba.height, rgba.width * 4, QImage.Format.Format_RGBA8888,
        )
        return image.copy()

    def frame_delay(self, index: int = 0) -> int:
        if not self.info.animated or isinstance(self._image, QImage):
            return 0
        self._image.seek(index)
        return max(20, int(self._image.info.get("duration", 100)))

    def close(self) -> None:
        if isinstance(self._image, Image.Image):
            self._image.close()


class ImageLoader:
    def __init__(self) -> None:
        from pillow_heif import register_heif_opener

        register_heif_opener()
        importlib.import_module("pillow_jxl")

    def open(self, path: Path) -> ImageDocument:
        selected = path.expanduser().resolve()
        if not selected.is_file():
            raise ImageLoadError("The image file was not found.")
        if selected.suffix.lower() in VECTOR_EXTENSIONS:
            return self._open_svg(selected)
        if selected.suffix.lower() in RAW_EXTENSIONS:
            return self._open_raw(selected)
        try:
            return self._open_pillow(selected)
        except Image.DecompressionBombError as error:
            raise ImageLoadError("Image dimensions exceed the safety limit.") from error
        except (UnidentifiedImageError, OSError, ValueError) as pillow_error:
            try:
                return self._open_qt(selected)
            except ImageLoadError as qt_error:
                raise ImageLoadError(
                    f"Unsupported or damaged image: {selected.name}. {qt_error}"
                ) from pillow_error

    def _open_pillow(self, path: Path) -> ImageDocument:
        image = Image.open(path)
        try:
            self._check_pixels(*image.size)
            frame_count = getattr(image, "n_frames", 1)
            format_name = image.format or path.suffix.lstrip(".").upper()
            animated = frame_count > 1 and format_name.upper() in ANIMATED_FORMATS
            info = ImageInfo(
                path, format_name, image.width, image.height,
                frame_count, animated, path.stat().st_size, image_metadata(image),
            )
            return ImageDocument(info, image)
        except Exception:
            image.close()
            raise

    def _open_qt(self, path: Path) -> ImageDocument:
        reader = QImageReader(str(path))
        reader.setAutoTransform(True)
        dimensions = reader.size()
        if dimensions.isValid():
            self._check_pixels(dimensions.width(), dimensions.height())
        image = reader.read()
        if image.isNull():
            raise ImageLoadError(reader.errorString())
        self._check_pixels(image.width(), image.height())
        if image.colorSpace().isValid():
            image.convertToColorSpace(QColorSpace(QColorSpace.NamedColorSpace.SRgb))
        format_name = bytes(reader.format().data()).decode("ascii", errors="replace").upper()
        info = ImageInfo(
            path, format_name or path.suffix.lstrip(".").upper(),
            image.width(), image.height(), 1, False, path.stat().st_size,
        )
        return ImageDocument(info, image)

    def _open_svg(self, path: Path) -> ImageDocument:
        try:
            if path.suffix.lower() == ".svgz":
                with gzip.open(path, "rb") as source:
                    payload = source.read(MAX_SVG_BYTES + 1)
            else:
                with path.open("rb") as source:
                    payload = source.read(MAX_SVG_BYTES + 1)
        except (OSError, EOFError) as error:
            raise ImageLoadError("The SVG file could not be read.") from error
        if len(payload) > MAX_SVG_BYTES:
            raise ImageLoadError("SVG exceeds the 16 MB safety limit.")
        renderer = QSvgRenderer(QByteArray(payload))
        if not renderer.isValid():
            raise ImageLoadError("The SVG file is invalid or unsupported.")
        dimensions = renderer.defaultSize()
        if not dimensions.isValid() or dimensions.isEmpty():
            dimensions = QSize(800, 600)
        self._check_pixels(dimensions.width(), dimensions.height())
        image = QImage(dimensions, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        try:
            renderer.render(painter)
        finally:
            painter.end()
        info = ImageInfo(
            path, "SVG", dimensions.width(), dimensions.height(),
            1, False, path.stat().st_size,
        )
        return ImageDocument(info, image)

    def _open_raw(self, path: Path) -> ImageDocument:
        import rawpy

        try:
            with rawpy.imread(str(path)) as raw:
                self._check_pixels(raw.sizes.width, raw.sizes.height)
                rgb = raw.postprocess(
                    use_camera_wb=True, no_auto_bright=True, output_bps=8,
                )
            height, width, _ = rgb.shape
            self._check_pixels(width, height)
            image = Image.fromarray(rgb).convert("RGBA")
            info = ImageInfo(
                path, path.suffix.lstrip(".").upper(), width, height,
                1, False, path.stat().st_size,
            )
            return ImageDocument(info, image)
        except (OSError, ValueError, RuntimeError, rawpy.LibRawError) as error:
            raise ImageLoadError("The camera RAW format or file could not be decoded.") from error

    @staticmethod
    def _check_pixels(width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width * height > MAX_PIXELS:
            raise ImageLoadError("Image dimensions exceed the 100-megapixel safety limit.")
