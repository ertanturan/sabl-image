from pathlib import Path
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QByteArray, QSettings
from PySide6.QtGui import QCloseEvent
from PySide6.QtNetwork import QNetworkReply
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox, QPushButton

from sabl_images.services.updates import AvailableUpdate
from sabl_images.ui.update_available_dialog import UpdateAvailableDialog
from sabl_images.ui.update_controller import UpdateController
from sabl_images.ui.window import MainWindow

LATEST = (
    b'{"tag_name":"v9.0.0","body":"New viewer.",'
    b'"draft":false,"prerelease":false}'
)


@pytest.fixture
def update_settings(tmp_path: Path) -> QSettings:
    return QSettings(str(tmp_path / "updates.ini"), QSettings.Format.IniFormat)


@pytest.fixture
def update_window(qt_app: QApplication, update_settings: QSettings) -> MainWindow:
    window = MainWindow(settings=update_settings)
    window._updates._startup_timer.stop()

    yield window

    window.close()


@pytest.fixture
def update_controller(update_window: MainWindow) -> UpdateController:
    return update_window._updates


def test_help_actions_available_without_image(update_controller: UpdateController) -> None:
    actual = update_controller.check_updates_action.isEnabled()

    assert actual is True
    assert update_controller.whats_new_action.isEnabled() is True
    assert update_controller.auto_updates_action.isChecked() is True
    assert update_controller.notice.isHidden() is True


def test_manual_update_check_uses_public_github(update_controller: UpdateController) -> None:
    reply = Mock()
    network = Mock()
    network.get.return_value = reply
    update_controller._network = network

    update_controller.check_updates()

    network.get.assert_called_once()
    request = network.get.call_args.args[0]
    assert request.url().toString() == (
        "https://api.github.com/repos/ertanturan/sabl-image/releases/latest"
    )
    assert update_controller.check_updates_action.isEnabled() is False
    reply.finished.connect.assert_called_once()


def test_disabling_automatic_checks_preserves_manual_action(
    update_controller: UpdateController, update_settings: QSettings,
) -> None:
    network = Mock()
    update_controller._network = network

    update_controller.auto_updates_action.setChecked(False)
    update_controller.check_if_due()

    assert update_settings.value("updates/automatic", type=bool) is False
    assert update_controller.check_updates_action.isEnabled() is True
    network.get.assert_not_called()


def test_recent_check_does_not_start_network_request(
    update_controller: UpdateController, update_settings: QSettings, monkeypatch,
) -> None:
    update_settings.setValue("updates/last_successful_check", 999999.0)
    monkeypatch.setattr("sabl_images.ui.update_controller.time.time", lambda: 1000000.0)
    network = Mock()
    update_controller._network = network

    update_controller.check_if_due()

    network.get.assert_not_called()


def test_cached_release_shows_persistent_notice(
    qt_app: QApplication, update_settings: QSettings,
) -> None:
    update_settings.setValue("updates/latest_release_json", LATEST.decode("utf-8"))

    window = MainWindow(settings=update_settings)

    assert window._updates._available is not None
    assert window._updates.notice.text() == "Update available: v9.0.0"
    window.close()


def test_invalid_cache_is_ignored(
    qt_app: QApplication, update_settings: QSettings,
) -> None:
    update_settings.setValue("updates/latest_release_json", "invalid release")

    window = MainWindow(settings=update_settings)

    assert window._updates._available is None
    assert window._updates.notice.isHidden() is True
    window.close()


def test_successful_check_stores_release(
    update_controller: UpdateController, update_settings: QSettings,
) -> None:
    reply = Mock()
    reply.error.return_value = QNetworkReply.NetworkError.NoError
    reply.readAll.return_value = QByteArray(LATEST)
    update_controller._manual = False

    update_controller._finish_check(reply)

    assert update_controller._available is not None
    assert update_controller._available.version == "9.0.0"
    assert update_controller.notice.text() == "Update available: v9.0.0"
    assert update_settings.value("updates/latest_release_json") == LATEST.decode("utf-8")
    reply.deleteLater.assert_called_once()


def test_manual_network_error_shows_warning(
    update_controller: UpdateController, monkeypatch,
) -> None:
    reply = Mock()
    reply.error.return_value = QNetworkReply.NetworkError.ConnectionRefusedError
    update_controller._manual = True
    warning = Mock()
    monkeypatch.setattr(QMessageBox, "warning", warning)

    update_controller._finish_check(reply)

    warning.assert_called_once()
    assert update_controller.check_updates_action.isEnabled() is True
    reply.deleteLater.assert_called_once()


def test_invalid_manual_response_shows_warning(
    update_controller: UpdateController, monkeypatch,
) -> None:
    reply = Mock()
    reply.error.return_value = QNetworkReply.NetworkError.NoError
    reply.readAll.return_value = QByteArray(b"not json")
    update_controller._manual = True
    warning = Mock()
    monkeypatch.setattr(QMessageBox, "warning", warning)

    update_controller._finish_check(reply)

    warning.assert_called_once()
    assert update_controller._available is None


def test_clearing_update_hides_notice(update_controller: UpdateController) -> None:
    update_controller._set_available(
        AvailableUpdate("9.0.0", "Notes", "https://github.com/ertanturan/sabl-image")
    )

    update_controller._set_available(None)

    assert update_controller._available is None
    assert update_controller.notice.isHidden() is True


def test_no_new_release_shows_up_to_date(
    update_controller: UpdateController, monkeypatch,
) -> None:
    information = Mock()
    monkeypatch.setattr(QMessageBox, "information", information)

    update_controller._show_result(None)

    assert information.call_args.args[1] == "Up to date"


def test_available_release_opens_update_dialog(
    update_controller: UpdateController, monkeypatch,
) -> None:
    update_controller._set_available(
        AvailableUpdate("9.0.0", "Notes", "https://github.com/ertanturan/sabl-image")
    )
    display = Mock()
    monkeypatch.setattr(update_controller, "show_available_update", display)

    update_controller._show_result(update_controller._available)

    display.assert_called_once()


def test_whats_new_is_always_available(
    update_controller: UpdateController, monkeypatch,
) -> None:
    show = Mock(return_value=QDialog.DialogCode.Rejected)
    monkeypatch.setattr("sabl_images.ui.update_controller.WhatsNewDialog.exec", show)

    update_controller.show_whats_new()

    show.assert_called_once()


def test_source_checkout_cannot_run_installer(
    qt_app: QApplication,
) -> None:
    update = AvailableUpdate("9.0.0", "Notes", "https://github.com/ertanturan/sabl-image")

    dialog = UpdateAvailableDialog("0.1.0", update, can_install=False)

    install = dialog.findChild(QPushButton, "install_update_button")
    assert install is not None
    assert install.isEnabled() is False
    dialog.close()


def test_source_update_dialog_still_allows_github(
    qt_app: QApplication,
) -> None:
    update = AvailableUpdate("9.0.0", "Notes", "https://github.com/ertanturan/sabl-image")

    dialog = UpdateAvailableDialog("0.1.0", update, can_install=False)

    assert dialog.findChild(QPushButton, "view_release_button") is not None
    dialog.close()


def test_progress_reports_downloaded_bytes(update_controller: UpdateController) -> None:
    progress = Mock()
    update_controller._progress = progress

    update_controller._report_progress(32, 100)

    progress.setRange.assert_called_once_with(0, 100)
    progress.setValue.assert_called_once_with(32)


def test_controller_tracks_downloaded_file(
    update_controller: UpdateController, tmp_path: Path,
) -> None:
    expected = tmp_path / "installer.exe"

    update_controller._record_download(str(expected))

    assert update_controller._download_path == expected


def test_controller_tracks_download_error(update_controller: UpdateController) -> None:
    expected = "Connection failed"

    update_controller._record_error(expected)

    assert update_controller._download_error == expected


def test_cancelling_download_requests_interruption(update_controller: UpdateController) -> None:
    thread = Mock()
    update_controller._thread = thread

    update_controller.cancel_download()

    thread.requestInterruption.assert_called_once()


def test_download_not_in_progress_at_launch(update_controller: UpdateController) -> None:
    expected = False

    actual = update_controller.download_in_progress

    assert actual is expected


def test_download_failure_displays_error(
    update_controller: UpdateController, monkeypatch,
) -> None:
    thread = Mock()
    thread.isInterruptionRequested.return_value = False
    update_controller._thread = thread
    update_controller._download_error = "Connection lost"
    warning = Mock()
    monkeypatch.setattr(QMessageBox, "warning", warning)

    update_controller._finish_download()

    assert warning.call_args.args[1] == "Update failed"
    assert update_controller._thread is None
    thread.deleteLater.assert_called_once()


def test_cancelled_download_does_not_show_error(
    update_controller: UpdateController, monkeypatch,
) -> None:
    thread = Mock()
    thread.isInterruptionRequested.return_value = True
    update_controller._thread = thread
    warning = Mock()
    monkeypatch.setattr(QMessageBox, "warning", warning)

    update_controller._finish_download()

    warning.assert_not_called()
    assert update_controller._thread is None


def test_verified_download_launches_installer(
    update_controller: UpdateController, tmp_path: Path, monkeypatch,
) -> None:
    installer = tmp_path / "Simple-Images-Setup-v9.0.0-x64.exe"
    installer.write_bytes(b"verified")
    thread = Mock()
    thread.isInterruptionRequested.return_value = False
    update_controller._thread = thread
    update_controller._download_path = installer
    launch = Mock()
    close = Mock()
    monkeypatch.setattr(
        "sabl_images.ui.update_controller.launch_verified_installer", launch
    )
    monkeypatch.setattr(update_controller._window, "close", close)

    update_controller._finish_download()

    launch.assert_called_once()
    close.assert_called_once()


def test_failed_update_launch_removes_installer(
    update_controller: UpdateController, tmp_path: Path, monkeypatch,
) -> None:
    installer = tmp_path / "installer.exe"
    installer.write_bytes(b"verified")
    thread = Mock()
    thread.isInterruptionRequested.return_value = False
    update_controller._thread = thread
    update_controller._download_path = installer
    warning = Mock()
    monkeypatch.setattr(QMessageBox, "warning", warning)
    monkeypatch.setattr(
        "sabl_images.ui.update_controller.launch_verified_installer",
        Mock(side_effect=OSError("PowerShell unavailable")),
    )

    update_controller._finish_download()

    assert installer.exists() is False
    warning.assert_called_once()


def test_closing_during_update_cancels_download(
    update_window: MainWindow, monkeypatch,
) -> None:
    thread = Mock()
    monkeypatch.setattr(update_window._updates, "_thread", thread)
    event = QCloseEvent()

    update_window.closeEvent(event)

    assert event.isAccepted() is False
    thread.requestInterruption.assert_called_once()


def test_automatic_check_requests_public_github(update_controller: UpdateController) -> None:
    network = Mock()
    update_controller._network = network

    update_controller.check_if_due()

    network.get.assert_called_once()
    assert network.get.call_args.args[0].url().toString() == (
        "https://api.github.com/repos/ertanturan/sabl-image/releases/latest"
    )
    assert update_controller.check_updates_action.isEnabled() is False


def test_manual_check_joins_pending_automatic_request(update_controller: UpdateController) -> None:
    network = Mock()
    update_controller._network = network
    update_controller.check_if_due()

    update_controller.check_updates()

    network.get.assert_called_once()
    assert update_controller._manual is True


def test_manual_check_cancels_scheduled_startup_check(update_controller: UpdateController) -> None:
    network = Mock()
    update_controller._network = network
    update_controller._startup_timer.start(250)

    update_controller.check_updates()

    assert update_controller._startup_timer.isActive() is False
    network.get.assert_called_once()
