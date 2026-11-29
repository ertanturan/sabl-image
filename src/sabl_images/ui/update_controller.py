import os
import sys
import time
from pathlib import Path
from typing import cast

from PySide6.QtCore import QObject, QSettings, QTimer, QUrl
from PySide6.QtGui import QAction
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtWidgets import QDialog, QMainWindow, QMenu, QMessageBox, QProgressDialog, QPushButton

from sabl_images import __version__
from sabl_images.services.release_notes import installed_release_notes
from sabl_images.services.update_launcher import launch_verified_installer
from sabl_images.services.updates import AvailableUpdate, automatic_check_due, parse_latest_release
from sabl_images.ui.update_available_dialog import UpdateAvailableDialog
from sabl_images.ui.update_download_thread import UpdateDownloadThread
from sabl_images.ui.whats_new_dialog import WhatsNewDialog


class UpdateController(QObject):
    def __init__(self, window: QMainWindow, settings: QSettings | None = None) -> None:
        super().__init__(window)
        self._window = window
        self._settings = settings or QSettings("SABL", "Simple Images")
        self._network = QNetworkAccessManager(self)
        self._reply: QNetworkReply | None = None
        self._manual = False
        self._available: AvailableUpdate | None = None
        self._thread: UpdateDownloadThread | None = None
        self._progress: QProgressDialog | None = None
        self._download_path: Path | None = None
        self._download_error: str | None = None
        self.notice = QPushButton(window)
        self.notice.setObjectName("update_available_button")
        self.notice.clicked.connect(self.show_available_update)
        self._window.statusBar().addPermanentWidget(self.notice)
        self.notice.hide()
        self._restore_cache()
        self._announce_upgrade()

    def attach_menu(self, menu: QMenu) -> None:
        self.whats_new_action = QAction("What's New", self)
        self.whats_new_action.triggered.connect(self.show_whats_new)
        menu.addAction(self.whats_new_action)
        self.check_updates_action = QAction("Check for Updates", self)
        self.check_updates_action.triggered.connect(self.check_updates)
        menu.addAction(self.check_updates_action)
        self.auto_updates_action = QAction("Automatically Check for Updates", self)
        self.auto_updates_action.setCheckable(True)
        self.auto_updates_action.setChecked(
            bool(self._settings.value("updates/automatic", True, type=bool))
        )
        self.auto_updates_action.toggled.connect(self._change_auto)
        menu.addAction(self.auto_updates_action)
        self._startup_timer = QTimer(self)
        self._startup_timer.setSingleShot(True)
        self._startup_timer.timeout.connect(self.check_if_due)
        self._startup_timer.start(250)

    def _announce_upgrade(self) -> None:
        previous = self._settings.value("releases/last_launched_version", "", type=str)
        self._settings.setValue("releases/last_launched_version", __version__)
        if previous and previous != __version__:
            QTimer.singleShot(0, self.show_whats_new)

    def show_whats_new(self) -> None:
        WhatsNewDialog(__version__, installed_release_notes(), self._window).exec()

    def _change_auto(self, enabled: bool) -> None:
        self._settings.setValue("updates/automatic", enabled)
        if enabled:
            self.check_if_due()

    def check_if_due(self) -> None:
        if not self.auto_updates_action.isChecked():
            return
        checked = cast(float, self._settings.value("updates/last_successful_check", 0.0, type=float))
        if automatic_check_due(checked, time.time()):
            self._request(manual=False)

    def check_updates(self) -> None:
        self._request(manual=True)

    def _request(self, manual: bool) -> None:
        if self._reply is not None:
            self._manual = self._manual or manual
            return
        self._startup_timer.stop()
        request = QNetworkRequest(
            QUrl("https://api.github.com/repos/ertanturan/sabl-image/releases/latest")
        )
        request.setRawHeader(b"User-Agent", b"Simple-Images")
        request.setRawHeader(b"Accept", b"application/vnd.github+json")
        request.setTransferTimeout(10000)
        reply = self._network.get(request)
        self._reply = reply
        self._manual = manual
        self.check_updates_action.setEnabled(False)
        reply.finished.connect(lambda: self._finish_check(reply))

    def _finish_check(self, reply: QNetworkReply) -> None:
        manual = self._manual
        self._reply = None
        self.check_updates_action.setEnabled(True)
        if reply.error() != QNetworkReply.NetworkError.NoError:
            if manual:
                QMessageBox.warning(self._window, "Update check failed", reply.errorString())
            reply.deleteLater()
            return
        payload = bytes(reply.readAll().data())
        try:
            update = parse_latest_release(payload, __version__)
        except ValueError as error:
            if manual:
                QMessageBox.warning(self._window, "Update check failed", str(error))
            reply.deleteLater()
            return
        reply.deleteLater()
        self._settings.setValue("updates/latest_release_json", payload.decode("utf-8"))
        self._settings.setValue("updates/last_successful_check", time.time())
        self._set_available(update)
        if manual:
            self._show_result(update)

    def _restore_cache(self) -> None:
        cached = str(self._settings.value("updates/latest_release_json", "", type=str))
        if not cached:
            return
        try:
            update = parse_latest_release(cached.encode("utf-8"), __version__)
        except ValueError:
            return
        self._set_available(update)

    def _set_available(self, update: AvailableUpdate | None) -> None:
        self._available = update
        if update is None:
            self.notice.hide()
            return
        self.notice.setText(f"Update available: v{update.version}")
        self.notice.setToolTip("View the newer release and its changes")
        self.notice.show()

    def _show_result(self, update: AvailableUpdate | None) -> None:
        if update is None:
            QMessageBox.information(
                self._window, "Up to date", f"Simple Images v{__version__} is up to date."
            )
            return
        self.show_available_update()

    def show_available_update(self) -> None:
        if self._available is None:
            return
        can_install = sys.platform == "win32" and bool(getattr(sys, "frozen", False))
        dialog = UpdateAvailableDialog(
            __version__, self._available, self._window, can_install=can_install
        )
        if dialog.exec() == QDialog.DialogCode.Accepted and can_install:
            self._start_download()

    def _start_download(self) -> None:
        if self._thread is not None or self._available is None:
            return
        self._download_path = None
        self._download_error = None
        progress = QProgressDialog("Fetching the verified installer...", "Cancel", 0, 0, self._window)
        progress.setWindowTitle("Updating Simple Images")
        progress.setMinimumDuration(0)
        progress.setAutoClose(False)
        progress.setAutoReset(False)
        progress.canceled.connect(self.cancel_download)
        self._progress = progress
        thread = UpdateDownloadThread(self._available.version)
        self._thread = thread
        thread.progress.connect(self._report_progress)
        thread.downloaded.connect(self._record_download)
        thread.failed.connect(self._record_error)
        thread.finished.connect(self._finish_download)
        progress.show()
        thread.start()

    def _report_progress(self, received: int, total: int) -> None:
        if self._progress is not None:
            self._progress.setLabelText("Downloading Simple Images update...")
            self._progress.setRange(0, total)
            self._progress.setValue(received)

    def _record_download(self, path: str) -> None:
        self._download_path = Path(path)

    def _record_error(self, reason: str) -> None:
        self._download_error = reason

    def cancel_download(self) -> None:
        if self._thread is not None:
            self._thread.requestInterruption()

    @property
    def download_in_progress(self) -> bool:
        return self._thread is not None

    def _finish_download(self) -> None:
        thread = self._thread
        if thread is None:
            return
        cancelled = thread.isInterruptionRequested()
        thread.deleteLater()
        self._thread = None
        if self._progress is not None:
            self._progress.close()
            self._progress.deleteLater()
            self._progress = None
        installer = self._download_path
        if cancelled or self._download_error is not None or installer is None:
            if installer is not None:
                self._discard(installer)
            if not cancelled:
                QMessageBox.warning(
                    self._window, "Update failed", self._download_error or "Download failed"
                )
            return
        try:
            launch_verified_installer(installer, Path(sys.executable), os.getpid())
        except OSError as error:
            self._discard(installer)
            QMessageBox.warning(self._window, "Update failed", str(error))
            return
        self._window.close()

    @staticmethod
    def _discard(installer: Path) -> None:
        installer.unlink(missing_ok=True)
        try:
            installer.parent.rmdir()
        except OSError:
            pass
