"""a2rs.fretmap — interface stub (D-002, D-008). Implemented in S-015."""

from __future__ import annotations

from .types import FretResult, FretNote, Tuning

MAX_SPAN = 4  # D-023 item 19
DEFAULT_WEIGHTS = {"w_pos": 0.2, "w_span": 1.0, "w_open": 0.3, "w_move": 1.0, "w_str": 0.2}


def solve(
    groups: list[list[FretNote]],
    tuning: Tuning,
    max_fret: int,
    capo: int = 0,
    weights: dict[str, float] = DEFAULT_WEIGHTS,
) -> FretResult:
    """D-008 Viterbi; exact search <= 8 notes, beam 64 above (D-029 item 7)."""
    raise NotImplementedError
