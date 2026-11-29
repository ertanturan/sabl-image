from pathlib import Path

import pytest
from PySide6.QtCore import QSettings

from sabl_images.services.recent import RecentImages


@pytest.fixture
def settings(tmp_path: Path) -> QSettings:
    return QSettings(str(tmp_path / "recent.ini"), QSettings.Format.IniFormat)


def test_recent_reorders_existing_image(settings: QSettings, tmp_path: Path) -> None:
    first = tmp_path / "first.png"
    second = tmp_path / "second.png"
    first.touch()
    second.touch()
    recent = RecentImages(settings)
    recent.record(first)
    recent.record(second)

    recent.record(first)

    assert recent.paths() == (first.resolve(), second.resolve())


def test_recent_ignores_deleted_images(settings: QSettings, tmp_path: Path) -> None:
    existing = tmp_path / "existing.png"
    existing.touch()
    settings.setValue("viewer/recent", [str(tmp_path / "missing.png"), str(existing)])
    recent = RecentImages(settings)

    actual = recent.paths()

    assert actual == (existing,)


def test_recent_rejects_malformed_setting(settings: QSettings) -> None:
    settings.setValue("viewer/recent", 123)
    recent = RecentImages(settings)

    actual = recent.paths()

    assert actual == ()


def test_recent_can_be_cleared(settings: QSettings, tmp_path: Path) -> None:
    path = tmp_path / "image.png"
    path.touch()
    recent = RecentImages(settings)
    recent.record(path)

    recent.clear()

    assert recent.paths() == ()
