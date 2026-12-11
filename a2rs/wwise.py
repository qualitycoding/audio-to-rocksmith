"""a2rs.wwise — interface stub (D-002). Implemented in S-023."""

from __future__ import annotations

from pathlib import Path


def convert(wav: Path, out_wem: Path, timeout_s: int = 600) -> Path:
    """D-019; raises WwiseNotFound (11) / WwiseFailed (12)."""
    raise NotImplementedError


def preview_excerpt(wav: Path, start: float, out_wav: Path) -> Path:
    """28 s excerpt with upstream's 2.5 s fade-in / 3.0 s fade-out (D-023 item 25)."""
    raise NotImplementedError
