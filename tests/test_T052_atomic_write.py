# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-052: io.atomic_write writes via temp + os.replace; a failure injected mid-write
leaves no partial file at the final path.

Req: D-021.
"""

from pathlib import Path

import pytest

from a2rs.io import atomic_write


def test_T052_atomic(tmp_path: Path, monkeypatch):
    target = tmp_path / "out" / "file.bin"
    atomic_write(target, b"hello")
    assert target.read_bytes() == b"hello"

    real_replace = __import__("os").replace

    def boom(*a, **k):
        raise OSError("injected")

    monkeypatch.setattr("os.replace", boom)
    with pytest.raises(OSError):
        atomic_write(target, b"partial-content-xxxxxxxx")
    monkeypatch.setattr("os.replace", real_replace)
    # final path still holds the complete old content, no partial file
    assert target.read_bytes() == b"hello"
