"""a2rs.package.volume — interface stub (D-002). Implemented in S-022."""

from __future__ import annotations

from pathlib import Path


def compute(wav: Path) -> float:
    """D-019/D-024 item 9: round_half_away_from_zero(-16 - L, 1), L = BS.1770 integrated loudness."""
    raise NotImplementedError
