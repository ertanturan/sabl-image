from pathlib import Path

from PySide6.QtCore import QSettings


class RecentImages:
    def __init__(self, settings: QSettings) -> None:
        self.settings = settings

    def paths(self) -> tuple[Path, ...]:
        values = self.settings.value("viewer/recent", [])
        if not isinstance(values, (list, tuple)):
            return ()
        return tuple(Path(value) for value in values if isinstance(value, str) and Path(value).is_file())

    def record(self, path: Path) -> None:
        resolved = path.resolve()
        paths = [resolved, *(item for item in self.paths() if item != resolved)]
        self.settings.setValue("viewer/recent", [str(item) for item in paths[:10]])

    def clear(self) -> None:
        self.settings.remove("viewer/recent")
