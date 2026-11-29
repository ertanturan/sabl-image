from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication

from sabl_images.ui.canvas import ImageCanvas


def test_canvas_ignores_zoom_without_an_image(qt_app: QApplication) -> None:
    canvas = ImageCanvas()

    canvas.zoom(1.25)

    assert canvas.transform().m11() == 1.0


def test_canvas_can_reset_to_actual_size(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))

    canvas.actual_size()

    assert canvas.transform().m11() == 1.0


def test_canvas_zooms_after_setting_image(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))
    canvas.actual_size()

    canvas.zoom(1.25)

    assert canvas.transform().m11() == 1.25


def test_canvas_rejects_nonpositive_zoom(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))
    canvas.actual_size()

    canvas.zoom(0)

    assert canvas.transform().m11() == 1.0


def test_canvas_fits_image_without_crashing(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.resize(400, 300)
    canvas.set_image(QPixmap(100, 80))

    canvas.fit_image()

    assert canvas.transform().m11() > 0
