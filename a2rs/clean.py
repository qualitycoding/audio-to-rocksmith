"""a2rs.clean — interface stub (D-002). Implemented in S-012."""

from __future__ import annotations

from .types import CleanResult, NoteEvent, TranscribeParams, Tuning


def run(
    events: list[NoteEvent],
    instrument: str,
    tuning: Tuning,
    max_fret: int,
    capo: int,
    auto_tuning: bool,
    params: TranscribeParams,
    strict: bool = False,
) -> CleanResult:
    """order: merge -> min-duration -> octave suppression -> range (D-007); strict rule D-024 item 1."""
    raise NotImplementedError
