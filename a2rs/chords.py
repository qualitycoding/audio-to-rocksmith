"""a2rs.chords — interface stub (D-002). Implemented in S-014."""

from __future__ import annotations

from .types import NoteEvent


def group(
    events: list[NoteEvent],
    window: float = 0.030,
    strum_max: float = 0.080,
    max_notes: int = 6,
) -> list[list[NoteEvent]]:
    """D-009b / D-028 item 19 (strum look-ahead first; 30 ms chaining; gaps <= window + 1e-9, D-026 item 17)."""
    raise NotImplementedError
