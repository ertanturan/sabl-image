import sys
from unittest.mock import Mock

from PySide6.QtWidgets import QApplication

from sabl_images import __version__
from sabl_images.main import main
from sabl_images.ui.window import MainWindow


def test_version_matches_initial_release() -> None:
    expected = "0.1.0"

    actual = __version__

    assert actual == expected


def test_main_sets_application_identity(qt_app: QApplication, monkeypatch) -> None:
    monkeypatch.setattr(sys, "argv", ["simple-images"])
    monkeypatch.setattr(QApplication, "exec", Mock(return_value=0))
    monkeypatch.setattr(MainWindow, "show", Mock())

    exit_code = main()

    assert exit_code == 0
    assert QApplication.applicationName() == "Simple Images"
    assert QApplication.organizationName() == "SABL"
