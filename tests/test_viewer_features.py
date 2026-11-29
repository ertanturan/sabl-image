from pathlib import Path

import pytest
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import QApplication

from sabl_images.services.images import ImageLoader
from sabl_images.ui.canvas import ImageCanvas
from sabl_images.ui.window import MainWindow


@pytest.fixture
def viewer(qt_app: QApplication, tmp_path: Path) -> MainWindow:
    settings = QSettings(str(tmp_path / "viewer.ini"), QSettings.Format.IniFormat)
    settings.setValue("updates/automatic", False)
    window = MainWindow(settings=settings)

    yield window

    window.close()


@pytest.fixture
def image_pair(tmp_path: Path) -> tuple[Path, Path]:
    first = tmp_path / "first.png"
    second = tmp_path / "second.png"
    Image.new("RGB", (8, 5), "red").save(first)
    Image.new("RGB", (9, 6), "blue").save(second)
    return first, second


@pytest.mark.parametrize(("extension", "format_name"), [
    (".avif", "AVIF"),
    (".heic", "HEIF"),
    (".jxl", "JXL"),
])
def test_additional_raster_codec_round_trip(tmp_path: Path, extension: str, format_name: str) -> None:
    loader = ImageLoader()
    path = tmp_path / ("photo" + extension)
    Image.new("RGB", (16, 12), "red").save(path, format=format_name)

    document = loader.open(path)
    frame = document.render_frame()

    assert frame.width() == 16
    assert frame.height() == 12
    document.close()


def test_rotation_changes_display_dimensions(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(20, 10))

    canvas.rotate(90)

    assert canvas.sceneRect().width() == 10
    assert canvas.sceneRect().height() == 20


def test_flip_changes_display_pixels(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    from PySide6.QtGui import QImage
    image = QImage(2, 1, QImage.Format.Format_RGB32)
    image.setPixelColor(0, 0, QColor("red"))
    image.setPixelColor(1, 0, QColor("blue"))
    canvas.set_image(QPixmap.fromImage(image))

    canvas.flip()

    assert canvas._item.pixmap().toImage().pixelColor(0, 0) == QColor("blue")


def test_background_load_populates_adjacent_thumbnails(viewer: MainWindow, image_pair, qtbot) -> None:
    first, second = image_pair

    with qtbot.waitSignal(viewer.image_loaded, timeout=5000) as result:
        viewer.request_image(first)

    assert result.args == [True]
    assert viewer._thumbnails.count() == 2
    assert viewer.windowTitle() == "first.png | Simple Images"


def test_slideshow_starts_with_multiple_images(viewer: MainWindow, image_pair) -> None:
    first, second = image_pair
    viewer.open_image(first)

    viewer._toggle_slideshow()

    assert viewer._slideshow.isActive()
    assert viewer._slideshow.interval() == 3000


def test_slideshow_stops_when_toggled(viewer: MainWindow, image_pair) -> None:
    first, second = image_pair
    viewer.open_image(first)
    viewer._toggle_slideshow()

    viewer._toggle_slideshow()

    assert not viewer._slideshow.isActive()
