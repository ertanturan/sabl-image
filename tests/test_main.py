import sys
from importlib.metadata import version
from pathlib import Path
from unittest.mock import Mock

from PySide6.QtWidgets import QApplication

from sabl_images import __version__
from sabl_images.main import main
from sabl_images.ui.window import MainWindow
from versioning import check_version


def test_version_matches_release_files() -> None:
    root = Path(__file__).resolve().parents[1]

    actual = check_version(root)

    assert actual == __version__


def test_installed_metadata_matches_application_version() -> None:
    package_name = "sabl-images"

    actual = version(package_name)

    assert actual == __version__


def test_main_sets_application_identity(qt_app: QApplication, monkeypatch) -> None:
    monkeypatch.setattr(sys, "argv", ["simple-images"])
    monkeypatch.setattr(QApplication, "exec", Mock(return_value=0))
    monkeypatch.setattr(MainWindow, "show", Mock())

    exit_code = main()

    assert exit_code == 0
    assert QApplication.applicationName() == "Simple Images"
    assert QApplication.organizationName() == "SABL"
