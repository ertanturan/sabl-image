import gzip
from pathlib import Path
from unittest.mock import Mock

import pytest
from PIL import Image, UnidentifiedImageError
from PySide6.QtGui import QImage

from sabl_images.services.images import ImageLoadError, ImageLoader


@pytest.fixture
def png_path(tmp_path: Path) -> Path:
    path = tmp_path / "sample.png"
    Image.new("RGBA", (6, 4), "red").save(path)
    return path


@pytest.fixture
def gif_path(tmp_path: Path) -> Path:
    path = tmp_path / "animated.gif"
    first = Image.new("RGB", (6, 4), "red")
    second = Image.new("RGB", (6, 4), "blue")
    first.save(path, save_all=True, append_images=[second], duration=60, loop=0)
    return path


def test_loader_renders_png_and_reports_information(png_path: Path) -> None:
    loader = ImageLoader()

    document = loader.open(png_path)
    frame = document.render_frame()

    assert document.info.format_name == "PNG"
    assert document.info.width == 6
    assert document.info.height == 4
    assert document.info.frame_count == 1
    assert document.info.animated is False
    assert document.info.file_bytes > 0
    assert isinstance(frame, QImage)
    assert frame.size().width() == 6
    document.close()


def test_loader_rejects_missing_file(tmp_path: Path) -> None:
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="not found"):
        loader.open(tmp_path / "missing.png")


def test_loader_rejects_unrecognized_image(tmp_path: Path) -> None:
    path = tmp_path / "invalid.png"
    path.write_bytes(b"this is not an image")
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="Unsupported or damaged"):
        loader.open(path)


def test_loader_renders_svg(tmp_path: Path) -> None:
    path = tmp_path / "graphic.svg"
    path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="15" height="7"><rect width="15" height="7" fill="red"/></svg>', encoding="utf-8")
    loader = ImageLoader()

    document = loader.open(path)

    assert document.info.format_name == "SVG"
    assert document.render_frame().width() == 15
    assert document.render_frame().height() == 7


def test_loader_renders_compressed_svg(tmp_path: Path) -> None:
    path = tmp_path / "graphic.svgz"
    payload = b'<svg xmlns="http://www.w3.org/2000/svg" width="12" height="8"/>'
    path.write_bytes(gzip.compress(payload))
    loader = ImageLoader()

    document = loader.open(path)

    assert document.info.format_name == "SVG"
    assert document.render_frame().size().height() == 8


def test_loader_rejects_invalid_svg(tmp_path: Path) -> None:
    path = tmp_path / "invalid.svg"
    path.write_bytes(b"not svg")
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="invalid"):
        loader.open(path)


def test_loader_rejects_invalid_compressed_svg(tmp_path: Path) -> None:
    path = tmp_path / "invalid.svgz"
    path.write_bytes(b"not gzip")
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="could not be read"):
        loader.open(path)


def test_loader_rejects_oversized_svg(tmp_path: Path) -> None:
    path = tmp_path / "huge.svg"
    path.write_bytes(b"<svg>" + b" " * (16 * 1024 * 1024) + b"</svg>")
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="16 MB"):
        loader.open(path)


def test_loader_rejects_invalid_raw(tmp_path: Path) -> None:
    path = tmp_path / "invalid.cr2"
    path.write_bytes(b"not raw")
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="camera RAW"):
        loader.open(path)


def test_loader_rejects_excessive_pixel_dimensions() -> None:
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="100-megapixel"):
        loader._check_pixels(20000, 20000)


def test_loader_rejects_zero_dimensions() -> None:
    loader = ImageLoader()

    with pytest.raises(ImageLoadError, match="100-megapixel"):
        loader._check_pixels(0, 10)


def test_document_rejects_invalid_frame_index(png_path: Path) -> None:
    document = ImageLoader().open(png_path)

    with pytest.raises(IndexError, match="out of range"):
        document.render_frame(1)


def test_document_static_image_has_no_frame_delay(png_path: Path) -> None:
    document = ImageLoader().open(png_path)

    actual = document.frame_delay()

    assert actual == 0


def test_document_handles_animated_gif(gif_path: Path) -> None:
    document = ImageLoader().open(gif_path)

    frame = document.render_frame(1)

    assert document.info.frame_count == 2
    assert document.info.animated is True
    assert document.frame_delay(1) == 60
    assert frame.width() == 6


def test_document_clamps_short_animation_delay(tmp_path: Path) -> None:
    path = tmp_path / "quick.gif"
    first = Image.new("RGB", (5, 5), "red")
    second = Image.new("RGB", (5, 5), "green")
    first.save(path, save_all=True, append_images=[second], duration=0, loop=0)
    document = ImageLoader().open(path)

    actual = document.frame_delay(0)

    assert actual >= 20


def test_loader_uses_qt_if_pillow_cannot_decode(png_path: Path, monkeypatch) -> None:
    loader = ImageLoader()
    monkeypatch.setattr(loader, "_open_pillow", Mock(side_effect=UnidentifiedImageError("missing")))

    document = loader.open(png_path)

    assert document.info.width == 6
    assert isinstance(document.render_frame(), QImage)
