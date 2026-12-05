import sys
from pathlib import Path
from unittest.mock import Mock

import pytest
from PIL import Image
from PySide6.QtCore import QSettings, QUrl
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QApplication, QMessageBox

from sabl_images.ui.window import MainWindow


@pytest.fixture
def window(qt_app: QApplication, tmp_path: Path) -> MainWindow:
    settings = QSettings(str(tmp_path / "viewer.ini"), QSettings.Format.IniFormat)
    settings.setValue("updates/automatic", False)
    viewer = MainWindow(settings=settings)

    yield viewer

    viewer.close()


@pytest.fixture
def png_path(tmp_path: Path) -> Path:
    path = tmp_path / "photo.png"
    Image.new("RGB", (8, 5), "red").save(path)
    return path


@pytest.fixture
def gif_path(tmp_path: Path) -> Path:
    path = tmp_path / "animated.gif"
    first = Image.new("RGB", (6, 4), "red")
    second = Image.new("RGB", (6, 4), "blue")
    first.save(path, save_all=True, append_images=[second], duration=100, loop=0)
    return path


def test_window_starts_on_welcome_screen(window: MainWindow) -> None:
    expected = "Simple Images"

    actual = window.windowTitle()

    assert actual == expected
    assert window._open_action.isEnabled() is True
    assert window._next_action.isEnabled() is False


def test_window_opens_image_without_modifying_file(window: MainWindow, png_path: Path) -> None:
    original = png_path.read_bytes()

    success = window.open_image(png_path)

    assert success is True
    assert window.windowTitle() == "photo.png | Simple Images"
    assert "8 x 5" in window._location_label.text()
    assert window._fit_action.isEnabled() is True
    assert png_path.read_bytes() == original


def test_window_navigates_images(window: MainWindow, png_path: Path, qtbot) -> None:
    next_image = png_path.parent / "photo2.png"
    Image.new("RGB", (9, 6), "blue").save(next_image)
    window.open_image(png_path)

    with qtbot.waitSignal(window.image_loaded, timeout=5000):
        window._navigate(1)

    assert window.windowTitle() == "photo2.png | Simple Images"
    assert window._previous_action.isEnabled() is True


def test_window_wraps_navigation(window: MainWindow, png_path: Path, qtbot) -> None:
    next_image = png_path.parent / "photo2.png"
    Image.new("RGB", (9, 6), "blue").save(next_image)
    window.open_image(png_path)

    with qtbot.waitSignal(window.image_loaded, timeout=5000):
        window._navigate(-1)

    assert window.windowTitle() == "photo2.png | Simple Images"


def test_window_does_not_navigate_without_image(window: MainWindow) -> None:
    expected = "Simple Images"

    window._navigate(1)

    assert window.windowTitle() == expected


def test_window_shows_error_without_replacing_image(
    window: MainWindow, png_path: Path, monkeypatch,
) -> None:
    window.open_image(png_path)
    message = Mock(return_value=QMessageBox.StandardButton.Ok)
    monkeypatch.setattr(QMessageBox, "warning", message)

    success = window.open_image(png_path.parent / "absent.png")

    assert success is False
    assert window.windowTitle() == "photo.png | Simple Images"
    message.assert_called_once()


def test_window_displays_file_information(
    window: MainWindow, png_path: Path, monkeypatch,
) -> None:
    window.open_image(png_path)
    message = Mock(return_value=QMessageBox.StandardButton.Ok)
    monkeypatch.setattr(QMessageBox, "information", message)

    window._show_information()

    assert "Image information" == message.call_args.args[1]
    assert "photo.png" in message.call_args.args[2]


def test_window_information_does_nothing_without_image(
    window: MainWindow, monkeypatch,
) -> None:
    message = Mock()
    monkeypatch.setattr(QMessageBox, "information", message)

    window._show_information()

    message.assert_not_called()


def test_window_plays_animated_gif(window: MainWindow, gif_path: Path) -> None:
    window.open_image(gif_path)

    active = window._timer.isActive()

    assert active is True
    assert window._play_action.isVisible() is True


def test_window_steps_animated_gif(window: MainWindow, gif_path: Path) -> None:
    window.open_image(gif_path)

    window._step_frame(1)

    assert window._frame_index == 1
    assert window._timer.isActive() is False


def test_window_pauses_playback(window: MainWindow, gif_path: Path) -> None:
    window.open_image(gif_path)

    window._toggle_playback()

    assert window._timer.isActive() is False
    assert window._play_action.text() == "Play"


def test_window_resumes_playback(window: MainWindow, gif_path: Path) -> None:
    window.open_image(gif_path)
    window._toggle_playback()

    window._toggle_playback()

    assert window._timer.isActive() is True


def test_window_automatically_advances_frame(window: MainWindow, gif_path: Path) -> None:
    window.open_image(gif_path)

    window._advance_animation()

    assert window._frame_index == 1
    assert window._timer.isActive() is True


def test_window_ignores_frame_step_without_image(window: MainWindow) -> None:
    expected = 0

    window._step_frame(1)

    assert window._frame_index == expected


def test_window_updates_zoom_label(window: MainWindow) -> None:
    expected = "125%"

    window._update_zoom(125)

    assert window._zoom_label.text() == expected


def test_window_toggles_fullscreen(window: MainWindow) -> None:
    window._toggle_fullscreen()

    full_screen = window.isFullScreen()

    assert full_screen is True


def test_window_shows_about_dialog(window: MainWindow, monkeypatch) -> None:
    message = Mock()
    monkeypatch.setattr(QMessageBox, "about", message)

    window._show_about()

    assert message.call_args.args[1] == "About Simple Images"


def test_window_opens_default_apps_information_on_other_platforms(
    window: MainWindow, monkeypatch,
) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    message = Mock()
    monkeypatch.setattr(QMessageBox, "information", message)

    window._open_default_apps()

    message.assert_called_once()


def test_window_open_in_explorer_ignores_empty_selection(window: MainWindow) -> None:
    expected = "Simple Images"

    window._show_in_explorer()

    assert window.windowTitle() == expected


def test_window_can_reveal_parent_folder(
    window: MainWindow, png_path: Path, monkeypatch,
) -> None:
    window.open_image(png_path)
    monkeypatch.setattr(sys, "platform", "linux")
    open_url = Mock(return_value=True)
    monkeypatch.setattr("sabl_images.ui.window.QDesktopServices.openUrl", open_url)

    window._show_in_explorer()

    open_url.assert_called_once_with(QUrl.fromLocalFile(str(png_path.parent)))


def test_window_accepts_local_file_drag(window: MainWindow, png_path: Path) -> None:
    event = Mock()
    event.mimeData.return_value.hasUrls.return_value = True
    event.mimeData.return_value.urls.return_value = [QUrl.fromLocalFile(str(png_path))]

    window.dragEnterEvent(event)

    event.acceptProposedAction.assert_called_once()


def test_window_rejects_nonfile_drag(window: MainWindow) -> None:
    event = Mock()
    event.mimeData.return_value.hasUrls.return_value = False

    window.dragEnterEvent(event)

    event.acceptProposedAction.assert_not_called()


def test_window_opens_local_file_drop(window: MainWindow, png_path: Path, qtbot) -> None:
    event = Mock()
    event.mimeData.return_value.urls.return_value = [QUrl.fromLocalFile(str(png_path))]

    with qtbot.waitSignal(window.image_loaded, timeout=5000):
        window.dropEvent(event)

    assert window.windowTitle() == "photo.png | Simple Images"
    event.acceptProposedAction.assert_called_once()


def test_window_zoom_in_shortcuts_match_pdf(window: MainWindow) -> None:
    expected = [QKeySequence("Ctrl++"), QKeySequence("Ctrl+=")]

    actual = window._zoom_in_action.shortcuts()

    assert actual == expected


def test_window_toolbar_zooms_to_125_percent(window: MainWindow, png_path: Path) -> None:
    window.open_image(png_path)
    window._canvas.actual_size()

    window._zoom_in_action.trigger()

    assert window._zoom_label.text() == "125%"


def test_window_zoom_actions_are_available_in_view_menu(window: MainWindow) -> None:
    view_menu = window.menuBar().actions()[1].menu()

    actions = view_menu.actions()

    assert window._zoom_in_action in actions
    assert window._zoom_out_action in actions
