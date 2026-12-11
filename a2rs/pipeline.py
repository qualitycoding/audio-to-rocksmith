"""a2rs.pipeline — interface stub (D-002, D-023 item 13, D-024 item 3). Implemented in S-018."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Literal

from .types import BeatGrid, LeadIn, NoteEvent


@dataclass(frozen=True)
class RunArgs:
    """Frozen dataclass mirroring D-011 (field names = flag names with `_`; D-025 item 16)."""

    stem: Path
    instrument: str
    tuning: str | tuple[int, ...] = "E"
    capo: int = 0
    max_fret: int = 22
    bpm: float | None = None
    first_beat: float | None = None
    time_signature: tuple[int, int] = (4, 4)
    auto_tuning: bool = False
    strict: bool = False
    force: bool = False
    artist: str | None = None
    title: str | None = None
    album: str | None = None
    year: int | None = None
    art: Path | None = None
    dlc_key: str | None = None
    preview_start: float | None = None
    audio_wem: Path | None = None
    audio_length: float | None = None
    audio_wem_preview: Path | None = None
    audio_offset: float = 0.0
    drop_early_notes: bool = False
    wwise_timeout: int = 600
    new_ids: bool = False
    review: bool = False
    resume_from: str | None = None
    events_json: Path | None = None
    out: Path = Path("out")
    work: Path | None = None
    seed: int = 0


def apply_lead_in(
    grid: BeatGrid,
    events: list[NoteEvent],
    audio_mode: Literal["wwise", "wem"],
    audio_offset: float = 0.0,
    drop_early: bool = False,
) -> LeadIn:
    """D-006a / D-024 item 3; pure function (T-027)."""
    raise NotImplementedError


def run(args: RunArgs, fault_hook: Callable[[str], None] | None = None) -> Path:
    """Whole build (D-002); fault_hook called at "<stage>:start"/"<stage>:done" for the
    stages load, transcribe, clean, beats, lead_in, fretmap, arrangement, validate, wem,
    package, verify (D-023 item 13)."""
    raise NotImplementedError
