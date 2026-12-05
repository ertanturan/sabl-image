from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap, QTransform, QWheelEvent
from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene, QGraphicsView


MIN_ZOOM = 0.25
MAX_ZOOM = 2.0
ZOOM_STEP = 1.25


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
        scale = self.transform().m11()
        if scale > MAX_ZOOM:
            self.scale(MAX_ZOOM / scale, MAX_ZOOM / scale)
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
        target = max(MIN_ZOOM, min(MAX_ZOOM, current * multiplier))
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
            delta = event.angleDelta().y() or event.pixelDelta().y()
            if delta:
                self.zoom(ZOOM_STEP ** (delta / 120))
            event.accept()
            return
        if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            delta = event.pixelDelta().y()
            if not delta:
                delta = event.angleDelta().y() * self.horizontalScrollBar().singleStep() / 40
            if delta:
                scrollbar = self.horizontalScrollBar()
                scrollbar.setValue(scrollbar.value() - round(delta))
                event.accept()
                return
        super().wheelEvent(event)
