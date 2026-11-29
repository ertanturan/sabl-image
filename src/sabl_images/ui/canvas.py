from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap, QTransform, QWheelEvent
from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene, QGraphicsView


class ImageCanvas(QGraphicsView):
    zoom_changed = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self._scene = QGraphicsScene(self)
        self._item = QGraphicsPixmapItem()
        self._scene.addItem(self._item)
        self.setScene(self._scene)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._fitted = True
        self._has_image = False
        self._rotation = 0
        self._flipped = False
        self._source = QPixmap()
        self._checkerboard()

    def _checkerboard(self) -> None:
        tile = QPixmap(24, 24)
        tile.fill(QColor("#313743"))
        painter = QPainter(tile)
        try:
            painter.fillRect(0, 0, 12, 12, QColor("#3b4250"))
            painter.fillRect(12, 12, 12, 12, QColor("#3b4250"))
        finally:
            painter.end()
        self.setBackgroundBrush(tile)

    def set_image(self, image: QPixmap, reset: bool = True) -> None:
        self._source = image
        self._has_image = not image.isNull()
        if reset:
            self._rotation = 0
            self._flipped = False
        self._apply_orientation()
        if reset:
            self.fit_image()

    def _apply_orientation(self) -> None:
        transform = QTransform().rotate(self._rotation)
        if self._flipped:
            transform.scale(-1, 1)
        image = self._source.transformed(transform)
        self._item.setPixmap(image)
        self._scene.setSceneRect(QRectF(image.rect()))

    def rotate(self, degrees: int) -> None:
        if not self._has_image:
            return
        self._rotation = (self._rotation + degrees) % 360
        self._apply_orientation()
        if self._fitted:
            self.fit_image()

    def flip(self) -> None:
        if not self._has_image:
            return
        self._flipped = not self._flipped
        self._apply_orientation()
        if self._fitted:
            self.fit_image()

    def fit_image(self) -> None:
        if not self._has_image:
            return
        self.resetTransform()
        self.fitInView(self._item, Qt.AspectRatioMode.KeepAspectRatio)
        self._fitted = True
        self._report_zoom()

    def actual_size(self) -> None:
        if not self._has_image:
            return
        self.resetTransform()
        self._fitted = False
        self._report_zoom()

    def zoom(self, multiplier: float) -> None:
        if not self._has_image or multiplier <= 0:
            return
        current = self.transform().m11()
        target = max(0.05, min(32.0, current * multiplier))
        self.scale(target / current, target / current)
        self._fitted = False
        self._report_zoom()

    def _report_zoom(self) -> None:
        self.zoom_changed.emit(round(self.transform().m11() * 100))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._fitted:
            self.fit_image()

    def wheelEvent(self, event: QWheelEvent) -> None:
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.zoom(1.15 if event.angleDelta().y() > 0 else 1 / 1.15)
            event.accept()
            return
        super().wheelEvent(event)
