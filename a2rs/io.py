"""a2rs.io — interface stub (D-002). Implemented in S-011."""

from __future__ import annotations

from pathlib import Path


def atomic_write(path: Path, data: bytes) -> None:
    """temp file + os.replace (T-052)."""
    raise NotImplementedError
