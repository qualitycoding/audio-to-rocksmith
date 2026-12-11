"""a2rs.transcribe — interface stub (D-002). Implemented in S-012."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .types import NoteEvent, TranscribeParams, Tuning


def run(
    audio: np.ndarray,
    sr: int,
    instrument: str,
    tuning: Tuning,
    max_fret: int,
    capo: int,
    params: TranscribeParams,
    cache_dir: Path,
) -> list[NoteEvent]:
    """(audio, sr, instrument, tuning, max_fret, capo, params, cache_dir) -> list[NoteEvent] (D-002)."""
    raise NotImplementedError
