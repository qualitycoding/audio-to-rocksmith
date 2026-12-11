"""a2rs.params — TranscribeParams loader (D-002, D-025 item 5; used by the pipeline in S-018)."""

from __future__ import annotations

import json
import os
from pathlib import Path

from .types import TranscribeParams

_DEFAULT = Path(__file__).with_name("params.json")


def path() -> str:
    """A2RS_PARAMS_PATH if set (D-025 item 5), else a2rs/params.json."""
    return os.environ.get("A2RS_PARAMS_PATH", str(_DEFAULT))


def load(instrument: str) -> TranscribeParams:
    """reads A2RS_PARAMS_PATH if set (D-025 item 5), else a2rs/params.json."""
    data = json.loads(Path(path()).read_text(encoding="utf-8"))
    sec = data[instrument]
    return TranscribeParams(
        onset_threshold=float(sec["onset_threshold"]),
        frame_threshold=float(sec["frame_threshold"]),
        minimum_note_length_ms=float(sec["minimum_note_length_ms"]),
        melodia_trick=bool(data.get("melodia_trick", sec.get("melodia_trick", True))),
        multiple_pitch_bends=bool(data.get("multiple_pitch_bends", sec.get("multiple_pitch_bends", True))),
    )
