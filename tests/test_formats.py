from pathlib import Path

from sabl_images.services.formats import is_candidate, supported_extensions


def test_supported_extensions_include_raster_vector_and_raw() -> None:
    expected = {".png", ".jpg", ".svg", ".svgz", ".cr2", ".dng"}

    actual = supported_extensions()

    assert expected.issubset(actual)


def test_candidate_accepts_known_file(tmp_path: Path) -> None:
    target = tmp_path / "photo.JPG"
    target.write_bytes(b"abc")

    actual = is_candidate(target, frozenset({".jpg"}))

    assert actual is True


def test_candidate_rejects_unsupported_file(tmp_path: Path) -> None:
    target = tmp_path / "photo.txt"
    target.write_bytes(b"abc")

    actual = is_candidate(target, frozenset({".jpg"}))

    assert actual is False


def test_candidate_rejects_missing_file(tmp_path: Path) -> None:
    target = tmp_path / "missing.png"

    actual = is_candidate(target, frozenset({".png"}))

    assert actual is False
