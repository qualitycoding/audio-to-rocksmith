"""a2rs.beats — interface stub (D-002). Implemented in S-013."""

from __future__ import annotations

import numpy as np

from .types import BeatGrid


def grid(
    audio: np.ndarray,
    sr: int,
    bpm: float | None = None,
    first_beat: float | None = None,
    ts: tuple[int, int] = (4, 4),
) -> BeatGrid:
    """D-006; x/8 -> InputError; raises BeatGridError (D-002)."""
    raise NotImplementedError
