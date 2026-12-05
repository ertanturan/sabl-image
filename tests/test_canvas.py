import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QPixmap, QWheelEvent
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


@pytest.mark.parametrize(("multiplier", "expected"), [
    (100.0, 2.0),
    (0.01, 0.25),
    (1.25, 1.25),
])
def test_canvas_clamps_manual_zoom(
    qt_app: QApplication, multiplier: float, expected: float,
) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))
    canvas.actual_size()

    canvas.zoom(multiplier)

    assert canvas.transform().m11() == pytest.approx(expected)


def test_canvas_fit_does_not_enlarge_beyond_200_percent(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.resize(400, 300)

    canvas.set_image(QPixmap(10, 10))

    assert canvas.transform().m11() == pytest.approx(2.0)


def test_canvas_ctrl_wheel_zooms_in(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))
    canvas.actual_size()
    event = QWheelEvent(
        QPointF(50, 50), QPointF(50, 50), QPoint(), QPoint(0, 120),
        Qt.MouseButton.NoButton, Qt.KeyboardModifier.ControlModifier,
        Qt.ScrollPhase.ScrollUpdate, False,
    )

    canvas.wheelEvent(event)

    assert canvas.transform().m11() == pytest.approx(1.25)
    assert event.isAccepted()


def test_canvas_ctrl_wheel_zooms_out(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))
    canvas.actual_size()
    event = QWheelEvent(
        QPointF(50, 50), QPointF(50, 50), QPoint(), QPoint(0, -120),
        Qt.MouseButton.NoButton, Qt.KeyboardModifier.ControlModifier,
        Qt.ScrollPhase.ScrollUpdate, False,
    )

    canvas.wheelEvent(event)

    assert canvas.transform().m11() == pytest.approx(0.8)


def test_canvas_ctrl_pixel_scroll_zooms(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.set_image(QPixmap(100, 80))
    canvas.actual_size()
    event = QWheelEvent(
        QPointF(50, 50), QPointF(50, 50), QPoint(0, 120), QPoint(),
        Qt.MouseButton.NoButton, Qt.KeyboardModifier.ControlModifier,
        Qt.ScrollPhase.ScrollUpdate, False,
    )

    canvas.wheelEvent(event)

    assert canvas.transform().m11() == pytest.approx(1.25)


def test_canvas_regular_wheel_scrolls_vertically(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.resize(250, 200)
    canvas.set_image(QPixmap(1200, 900))
    canvas.actual_size()
    canvas.verticalScrollBar().setValue(300)
    event = QWheelEvent(
        QPointF(100, 100), QPointF(100, 100), QPoint(), QPoint(0, 120),
        Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.ScrollUpdate, False,
    )

    canvas.wheelEvent(event)

    assert canvas.verticalScrollBar().value() < 300
    assert canvas.transform().m11() == 1.0


def test_canvas_shift_wheel_scrolls_horizontally(qt_app: QApplication) -> None:
    canvas = ImageCanvas()
    canvas.resize(250, 200)
    canvas.set_image(QPixmap(1200, 900))
    canvas.actual_size()
    canvas.horizontalScrollBar().setValue(300)
    event = QWheelEvent(
        QPointF(100, 100), QPointF(100, 100), QPoint(), QPoint(0, 120),
        Qt.MouseButton.NoButton, Qt.KeyboardModifier.ShiftModifier,
        Qt.ScrollPhase.ScrollUpdate, False,
    )

    canvas.wheelEvent(event)

    assert canvas.horizontalScrollBar().value() < 300
    assert canvas.transform().m11() == 1.0
