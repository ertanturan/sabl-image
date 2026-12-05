import os
import sys
from pathlib import Path

from PySide6.QtCore import QSettings, QSize, QTimer, Qt, QUrl, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QImage, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from sabl_images import __version__
from sabl_images.services.formats import supported_extensions
from sabl_images.services.images import ImageDocument, ImageLoadError, ImageLoader
from sabl_images.services.library import FolderLibrary
from sabl_images.services.loading import ImageLoadThread, LoadedImage, file_signature, load_image
from sabl_images.services.recent import RecentImages
from sabl_images.ui.canvas import ImageCanvas, ZOOM_STEP
from sabl_images.ui.update_controller import UpdateController


class MainWindow(QMainWindow):
    image_loaded = Signal(bool)
    def __init__(
        self, loader: ImageLoader | None = None, settings: QSettings | None = None
    ) -> None:
        super().__init__()
        self.setWindowTitle("Simple Images")
        self.resize(1120, 760)
        self.setMinimumSize(600, 400)
        self.setAcceptDrops(True)
        self._loader = loader if loader is not None else ImageLoader()
        self._document: ImageDocument | None = None
        self._library: FolderLibrary | None = None
        self._frame_index = 0
        self._settings = settings if settings is not None else QSettings("SABL", "Simple Images")
        self._recent = RecentImages(self._settings)
        self._worker: ImageLoadThread | None = None
        self._pending: Path | None = None
        self._cache: dict[Path, LoadedImage] = {}
        self._preloads: list[Path] = []
        self._closing = False
        self._slideshow = QTimer(self)
        self._slideshow.setInterval(3000)
        self._slideshow.timeout.connect(lambda: self._navigate(1))
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance_animation)
        self._canvas = ImageCanvas()
        self._canvas.setAcceptDrops(False)
        self._canvas.zoom_changed.connect(self._update_zoom)
        self._zoom_label = QLabel("100%")
        self._location_label = QLabel("")
        self._setup_style()
        self._setup_central()
        self._setup_toolbar()
        self._setup_menu()
        self._updates = UpdateController(self, self._settings)
        self._updates.attach_menu(self._help_menu)
        self._update_state()

    def _setup_style(self) -> None:
        self.setStyleSheet(
            "QMainWindow, QWidget { background: #20242c; color: #eef1f5; }"
            "QToolBar, QMenuBar, QStatusBar { background: #292e38; border: 0; }"
            "QToolButton { padding: 9px 12px; border: 0; border-radius: 7px; }"
            "QToolButton:hover, QMenu::item:selected { background: #414b5c; }"
            "QPushButton { background: #3769da; color: white; padding: 10px 22px;"
            " border: 0; border-radius: 7px; font-weight: 600; }"
            "QPushButton:hover { background: #487bea; }"
            "QLabel#heading { font-size: 30px; font-weight: 650; }"
            "QLabel#description { font-size: 14px; color: #abb4c4; }"
            "QMenu { background: #292e38; }"
        )

    def _setup_central(self) -> None:
        self._stack = QStackedWidget()
        self._welcome = QWidget()
        vertical = QVBoxLayout(self._welcome)
        vertical.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vertical.setSpacing(15)
        heading = QLabel("Simple Images")
        heading.setObjectName("heading")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description = QLabel("View images on your computer. Nothing is uploaded or changed.")
        description.setObjectName("description")
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel("Drop an image here, or choose a file to open")
        hint.setObjectName("description")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        open_button = QPushButton("Open image")
        open_button.clicked.connect(self.choose_image)
        open_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(open_button)
        buttons.addStretch()
        vertical.addWidget(heading)
        vertical.addWidget(description)
        vertical.addSpacing(20)
        vertical.addLayout(buttons)
        vertical.addWidget(hint)
        self._stack.addWidget(self._welcome)
        self._viewer = QWidget()
        viewer_layout = QVBoxLayout(self._viewer)
        viewer_layout.setContentsMargins(0, 0, 0, 0)
        viewer_layout.addWidget(self._canvas, 1)
        self._thumbnails = QListWidget()
        self._thumbnails.setViewMode(QListWidget.ViewMode.IconMode)
        self._thumbnails.setFlow(QListWidget.Flow.LeftToRight)
        self._thumbnails.setWrapping(False)
        self._thumbnails.setIconSize(QSize(96, 64))
        self._thumbnails.setFixedHeight(110)
        self._thumbnails.itemClicked.connect(self._select_thumbnail)
        viewer_layout.addWidget(self._thumbnails)
        self._stack.addWidget(self._viewer)
        self.setCentralWidget(self._stack)
        self.statusBar().addPermanentWidget(self._location_label, 1)
        self.statusBar().addPermanentWidget(self._zoom_label)

    def _action(self, label: str, callback, shortcut: str | None = None) -> QAction:
        action = QAction(label, self)
        action.triggered.connect(callback)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        return action

    def _setup_toolbar(self) -> None:
        toolbar = QToolBar("Image controls", self)
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.addToolBar(toolbar)
        self._open_action = self._action("Open", self.choose_image, "Ctrl+O")
        self._previous_action = self._action("Previous", lambda: self._navigate(-1), "Left")
        self._next_action = self._action("Next", lambda: self._navigate(1), "Right")
        self._fit_action = self._action("Fit", self._canvas.fit_image, "F")
        self._actual_action = self._action("100%", self._canvas.actual_size, "Ctrl+0")
        self._zoom_out_action = self._action("-", lambda: self._canvas.zoom(1 / ZOOM_STEP), "Ctrl+-")
        self._zoom_in_action = self._action("+", lambda: self._canvas.zoom(ZOOM_STEP))
        self._zoom_in_action.setShortcuts([
            QKeySequence("Ctrl++"),
            QKeySequence("Ctrl+="),
        ])
        self._previous_frame_action = self._action("Previous frame", lambda: self._step_frame(-1))
        self._next_frame_action = self._action("Next frame", lambda: self._step_frame(1))
        self._play_action = self._action("Pause", self._toggle_playback, "Space")
        for action in (self._open_action, self._previous_action, self._next_action):
            toolbar.addAction(action)
        toolbar.addSeparator()
        for action in (self._zoom_out_action, self._zoom_in_action, self._fit_action, self._actual_action):
            toolbar.addAction(action)
        toolbar.addSeparator()
        for action in (self._previous_frame_action, self._next_frame_action, self._play_action):
            toolbar.addAction(action)

    def _setup_menu(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction(self._open_action)
        self._recent_menu = file_menu.addMenu("Recent images")
        self._recent_menu.aboutToShow.connect(self._refresh_recent_menu)
        self._refresh_recent_menu()
        file_menu.addAction(self._action("Open recent folder", self._open_recent_folder))
        file_menu.addAction(self._action("Show in File Explorer", self._show_in_explorer, "Ctrl+E"))
        file_menu.addAction(self._action("Set as default image viewer", self._open_default_apps))
        file_menu.addSeparator()
        file_menu.addAction(self._action("Exit", self.close, "Alt+F4"))
        view_menu = self.menuBar().addMenu("View")
        for action in (
            self._previous_action, self._next_action, self._zoom_out_action,
            self._zoom_in_action, self._fit_action, self._actual_action,
        ):
            view_menu.addAction(action)
        view_menu.addAction(self._action("Rotate clockwise", lambda: self._canvas.rotate(90), "R"))
        view_menu.addAction(self._action("Rotate counterclockwise", lambda: self._canvas.rotate(-90), "Shift+R"))
        view_menu.addAction(self._action("Flip horizontally", self._canvas.flip, "H"))
        self._slideshow_action = self._action("Slideshow", self._toggle_slideshow, "F5")
        self._slideshow_action.setCheckable(True)
        view_menu.addAction(self._slideshow_action)
        view_menu.addAction(self._action("Full screen", self._toggle_fullscreen, "F11"))
        view_menu.addAction(self._action("Image information", self._show_information, "Alt+Enter"))
        self._help_menu = self.menuBar().addMenu("Help")
        self._help_menu.addAction(self._action("About Simple Images", self._show_about))

    def choose_image(self) -> None:
        patterns = " ".join("*" + extension for extension in sorted(supported_extensions()))
        recent = self._recent.paths()
        start = recent[0].parent if recent else Path.home()
        selected, _ = QFileDialog.getOpenFileName(
            self, "Open image", str(start), f"Images ({patterns});;All files (*)",
        )
        if selected:
            self.request_image(Path(selected))

    def open_image(self, path: Path) -> bool:
        try:
            loaded = load_image(self._loader, path)
        except (ImageLoadError, OSError, ValueError, IndexError) as error:
            self._show_load_error(str(error))
            return False
        self._accept_image(loaded)
        return True

    def request_image(self, path: Path) -> None:
        if self._closing:
            return
        self._pending = path.resolve()
        self._preloads.clear()
        self._location_label.setText(f"Loading {path.name}...")
        if self._worker is None:
            self._start_next_load()

    def _start_next_load(self) -> None:
        if self._closing or self._worker is not None:
            return
        if self._pending is not None:
            path = self._pending
            self._pending = None
            cached = self._cache.pop(path, None)
            if cached is not None:
                try:
                    valid = cached.signature == file_signature(path)
                except OSError:
                    valid = False
                if valid:
                    self._accept_image(cached)
                    self.image_loaded.emit(True)
                    self._schedule_preloads()
                    return
                cached.close()
            self._launch_worker(path, False)
        elif self._preloads:
            self._launch_worker(self._preloads.pop(0), True)

    def _launch_worker(self, path: Path, preload: bool) -> None:
        worker = ImageLoadThread(self._loader, path, preload)
        self._worker = worker
        worker.finished.connect(self._finish_load)
        worker.start()

    def _finish_load(self) -> None:
        worker = self._worker
        if worker is None:
            return
        self._worker = None
        result = worker.result
        if self._closing or (self._pending is not None and not worker.preload):
            if result is not None:
                result.close()
        elif worker.preload:
            if result is not None:
                self._accept_preload(worker.path, result)
        elif result is not None:
            self._accept_image(result)
            self.image_loaded.emit(True)
            self._schedule_preloads()
        else:
            self._show_load_error(worker.error or "Unknown image error")
            self.image_loaded.emit(False)
        worker.deleteLater()
        self._start_next_load()

    def _accept_image(self, loaded: LoadedImage) -> None:
        self._timer.stop()
        if self._document is not None:
            self._document.close()
        self._document = loaded.document
        self._library = loaded.library
        self._frame_index = 0
        self._canvas.set_image(QPixmap.fromImage(loaded.frame))
        self._stack.setCurrentWidget(self._viewer)
        self._recent.record(loaded.document.info.path)
        self.setWindowTitle(f"{loaded.document.info.path.name} | Simple Images")
        self._refresh_thumbnails(loaded.frame)
        self._update_state()
        self._resume_animation()

    def _show_load_error(self, message: str) -> None:
        self._slideshow.stop()
        self._slideshow_action.setChecked(False)
        self._update_state()
        QMessageBox.warning(self, "Cannot open image", message)

    def _neighbours(self) -> tuple[Path, ...]:
        if self._library is None:
            return ()
        return tuple(dict.fromkeys(self._library.adjacent(offset) for offset in (-1, 0, 1)))

    def _refresh_thumbnails(self, frame: QImage) -> None:
        self._thumbnails.clear()
        if self._document is None:
            return
        selected = self._document.info.path
        for path in self._neighbours():
            item = QListWidgetItem(path.name)
            item.setData(Qt.ItemDataRole.UserRole, str(path))
            item.setToolTip(str(path))
            self._thumbnails.addItem(item)
            if path == selected:
                self._set_thumbnail(item, frame)
                self._thumbnails.setCurrentItem(item)
            elif path in self._cache:
                self._set_thumbnail(item, self._cache[path].frame)
        self._thumbnails.setVisible(self._thumbnails.count() > 1)

    @staticmethod
    def _set_thumbnail(item: QListWidgetItem, frame: QImage) -> None:
        thumbnail = frame.scaled(
            96, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        )
        item.setIcon(QIcon(QPixmap.fromImage(thumbnail)))

    def _schedule_preloads(self) -> None:
        if self._document is None:
            return
        selected = self._document.info.path
        wanted = [path for path in self._neighbours() if path != selected]
        for path in tuple(self._cache):
            if path not in wanted:
                self._cache.pop(path).close()
        self._preloads = [path for path in wanted if path not in self._cache]
        self._start_next_load()

    def _accept_preload(self, path: Path, loaded: LoadedImage) -> None:
        for index in range(self._thumbnails.count()):
            item = self._thumbnails.item(index)
            if item.data(Qt.ItemDataRole.UserRole) == str(path):
                self._set_thumbnail(item, loaded.frame)
        if path in self._neighbours() and loaded.frame.width() * loaded.frame.height() <= 8_000_000:
            old = self._cache.pop(path, None)
            if old is not None:
                old.close()
            self._cache[path] = loaded
        else:
            loaded.close()

    def _select_thumbnail(self, item: QListWidgetItem) -> None:
        self.request_image(Path(str(item.data(Qt.ItemDataRole.UserRole))))

    def _refresh_recent_menu(self) -> None:
        self._recent_menu.clear()
        for path in self._recent.paths():
            action = self._recent_menu.addAction(str(path))
            action.triggered.connect(lambda checked=False, selected=path: self.request_image(selected))
        self._recent_menu.addSeparator()
        self._recent_menu.addAction("Clear recent images", self._recent.clear)

    def _open_recent_folder(self) -> None:
        paths = self._recent.paths()
        if paths:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(paths[0].parent)))

    def _toggle_slideshow(self) -> None:
        if self._slideshow.isActive():
            self._slideshow.stop()
        elif self._library is not None and self._library.total > 1:
            self._slideshow.start()
        self._slideshow_action.setChecked(self._slideshow.isActive())

    def _navigate(self, offset: int) -> None:
        if self._library is not None and self._library.total > 1:
            self.request_image(self._library.adjacent(offset))

    def _step_frame(self, offset: int) -> None:
        if self._document is None or self._document.info.frame_count < 2:
            return
        self._timer.stop()
        index = (self._frame_index + offset) % self._document.info.frame_count
        self._show_frame(index)
        self._update_state()

    def _show_frame(self, index: int) -> None:
        if self._document is None:
            return
        try:
            image = self._document.render_frame(index)
        except (ImageLoadError, OSError, ValueError, IndexError) as error:
            self._timer.stop()
            QMessageBox.warning(self, "Cannot display frame", str(error))
            return
        self._frame_index = index
        self._canvas.set_image(QPixmap.fromImage(image), reset=False)
        self._update_state()

    def _advance_animation(self) -> None:
        if self._document is None:
            return
        self._show_frame((self._frame_index + 1) % self._document.info.frame_count)
        if self._timer.isActive():
            self._timer.start(self._document.frame_delay(self._frame_index))

    def _resume_animation(self) -> None:
        if self._document is not None and self._document.info.animated:
            self._timer.start(self._document.frame_delay(self._frame_index))
        self._update_state()

    def _toggle_playback(self) -> None:
        if self._timer.isActive():
            self._timer.stop()
        else:
            self._resume_animation()
        self._update_state()

    def _update_zoom(self, value: int) -> None:
        self._zoom_label.setText(f"{value}%")

    def _update_state(self) -> None:
        info = self._document.info if self._document is not None else None
        library = self._library
        for action in (self._fit_action, self._actual_action, self._zoom_in_action, self._zoom_out_action):
            action.setEnabled(info is not None)
        self._slideshow_action.setEnabled(library is not None and library.total > 1)
        self._previous_action.setEnabled(library is not None and library.total > 1)
        self._next_action.setEnabled(library is not None and library.total > 1)
        has_frames = info is not None and info.frame_count > 1
        self._previous_frame_action.setVisible(has_frames)
        self._next_frame_action.setVisible(has_frames)
        self._play_action.setVisible(info is not None and info.animated)
        self._play_action.setText("Pause" if self._timer.isActive() else "Play")
        if info is None or library is None:
            self._location_label.setText("Open an image to begin")
            return
        counter = f"{library.position + 1}/{library.total}"
        frame = f" | Frame {self._frame_index + 1}/{info.frame_count}" if has_frames else ""
        self._location_label.setText(
            f"{info.path.name} | {info.width} x {info.height} | {info.format_name}"
            f" | {counter}{frame}"
        )

    def _toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _show_information(self) -> None:
        if self._document is None:
            return
        info = self._document.info
        QMessageBox.information(
            self, "Image information",
            f"Name: {info.path.name}\nPath: {info.path}\nFormat: {info.format_name}"
            f"\nDimensions: {info.width} x {info.height}"
            f"\nFrames/pages: {info.frame_count}\nFile size: {info.file_bytes:,} bytes"
            + "\n" + "\n".join(f"{key}: {value}" for key, value in info.metadata),
        )

    def _show_about(self) -> None:
        QMessageBox.about(
            self, "About Simple Images",
            f"Simple Images {__version__}\nOffline, read-only image viewer.\nMIT License.",
        )

    def _show_in_explorer(self) -> None:
        if self._document is None:
            return
        path = self._document.info.path
        if sys.platform == "win32":
            import subprocess

            subprocess.Popen(["explorer.exe", "/select,", str(path)])
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))

    def _open_default_apps(self) -> None:
        if sys.platform != "win32":
            QMessageBox.information(self, "Windows only", "Default apps are configured in Windows.")
            return
        os.startfile("ms-settings:defaultapps")

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls() and any(url.isLocalFile() for url in event.mimeData().urls()):
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            if url.isLocalFile():
                self.request_image(Path(url.toLocalFile()))
                event.acceptProposedAction()
                return

    def closeEvent(self, event) -> None:
        if self._updates.download_in_progress:
            self._updates.cancel_download()
            event.ignore()
            return
        self._closing = True
        self._pending = None
        self._preloads.clear()
        self._slideshow.stop()
        self._timer.stop()
        if self._worker is not None:
            self._worker.wait()
            if self._worker.result is not None:
                self._worker.result.close()
            self._worker.deleteLater()
            self._worker = None
        for loaded in self._cache.values():
            loaded.close()
        self._cache.clear()
        if self._document is not None:
            self._document.close()
        super().closeEvent(event)
