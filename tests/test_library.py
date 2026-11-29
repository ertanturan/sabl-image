from pathlib import Path

from sabl_images.services.library import FolderLibrary, natural_key


def test_natural_sort_orders_numeric_filenames() -> None:
    earlier = Path("image2.png")
    later = Path("image10.png")

    actual = natural_key(earlier) < natural_key(later)

    assert actual is True


def test_library_navigates_neighbours_in_natural_order(tmp_path: Path) -> None:
    first = tmp_path / "photo2.png"
    second = tmp_path / "photo10.png"
    first.write_bytes(b"abc")
    second.write_bytes(b"def")
    library = FolderLibrary(first, frozenset({".png"}))

    actual = library.adjacent(1)

    assert actual == second.resolve()
    assert library.total == 2
    assert library.position == 0


def test_library_wraps_to_last_image(tmp_path: Path) -> None:
    first = tmp_path / "photo2.png"
    last = tmp_path / "photo10.png"
    first.write_bytes(b"abc")
    last.write_bytes(b"def")
    library = FolderLibrary(first, frozenset({".png"}))

    actual = library.adjacent(-1)

    assert actual == last.resolve()


def test_library_preserves_selected_unknown_extension(tmp_path: Path) -> None:
    selected = tmp_path / "graphic.unknown"
    known = tmp_path / "photo.png"
    selected.write_bytes(b"abc")
    known.write_bytes(b"def")
    library = FolderLibrary(selected, frozenset({".png"}))

    actual = library.total

    assert actual == 2
    assert selected.resolve() in library.files
