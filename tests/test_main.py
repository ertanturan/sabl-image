from PySide6.QtWidgets import QApplication, QMainWindow

from sabl_images import __version__
from sabl_images.main import create_window, main


def test_version_matches_initial_release() -> None:
    expected = "0.1.0"

    actual = __version__

    assert actual == expected


def test_window_has_product_name(qt_app: QApplication) -> None:
    expected_title = "Simple Images"

    window = create_window()

    assert isinstance(window, QMainWindow)
    assert window.windowTitle() == expected_title
    window.close()


def test_main_sets_product_name(qt_app: QApplication, monkeypatch) -> None:
    monkeypatch.setattr(QApplication, "exec", lambda self: 0)

    exit_code = main()

    assert exit_code == 0
    assert QApplication.applicationName() == "Simple Images"
