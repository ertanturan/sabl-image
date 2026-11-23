import re
from pathlib import Path

from sabl_images.services.formats import is_candidate, supported_extensions


def natural_key(path: Path) -> tuple[tuple[int, int | str], ...]:
    parts = re.split(r"(\d+)", path.name.casefold())
    return tuple((1, int(part)) if part.isdigit() else (0, part) for part in parts)


class FolderLibrary:
    def __init__(self, path: Path, extensions: frozenset[str] | None = None) -> None:
        selected = path.resolve()
        known = extensions if extensions is not None else supported_extensions()
        paths = [
            candidate.resolve()
            for candidate in selected.parent.iterdir()
            if is_candidate(candidate, known)
        ]
        if selected not in paths:
            paths.append(selected)
        self.files = tuple(sorted(paths, key=natural_key))
        self.position = self.files.index(selected)

    def adjacent(self, offset: int) -> Path:
        if not self.files:
            raise ValueError("The folder contains no images.")
        return self.files[(self.position + offset) % len(self.files)]

    @property
    def total(self) -> int:
        return len(self.files)
