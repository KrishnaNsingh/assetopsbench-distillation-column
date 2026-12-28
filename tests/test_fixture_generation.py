import hashlib
from pathlib import Path

import pytest

from scripts import generate_fixtures as generator
from scripts.fixture_schema import DATA


def files(directory: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in directory.iterdir()}


def test_clean_builds_match_working_bytes_and_hashes(tmp_path: Path) -> None:
    first, second = tmp_path / "one", tmp_path / "two"
    generator.generate(first)
    generator.generate(second)
    a, b = files(first), files(second)
    assert a == b == files(DATA)
    assert {k: hashlib.sha256(v).hexdigest() for k, v in a.items()} == {
        k: hashlib.sha256(v).hexdigest() for k, v in b.items()
    }
    assert all(b"\r" not in v and v.endswith(b"\n") for v in a.values())
    generator.generate(DATA, check=True)


def test_drift_and_unrelated_files_preserved(tmp_path: Path) -> None:
    path = tmp_path / "data"
    path.mkdir()
    generator.generate(path)
    (path / "assays.csv").write_bytes(b"edited")
    (path / "notes.txt").write_bytes(b"user notes")
    before = files(path)
    for check in (True, False):
        with pytest.raises(ValueError):
            generator.generate(path, check=check)
        assert files(path) == before


def test_invalid_staging_preserves_previous_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    existing = tmp_path / "data"
    generator.generate(existing)
    before = files(existing)
    build = generator.build

    def invalid_build(directory: Path) -> None:
        build(directory)
        (directory / "assays.csv").write_bytes(b"truncated\n")

    monkeypatch.setattr(generator, "build", invalid_build)
    for destination in (existing, tmp_path / "new"):
        with pytest.raises(ValueError, match="columns"):
            generator.generate(destination)
    assert list(tmp_path.iterdir()) == [existing]
    assert files(existing) == before
