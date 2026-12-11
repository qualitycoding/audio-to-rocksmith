"""a2rs public types (D-002, D-024 item 2b).

FROZEN-ADJACENT: this module is product code, not a frozen test; the frozen
tests import these names, so the interface is fixed by D-002.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Tuning = tuple[int, ...]  # MIDI number of each open string, index 0 = lowest string

TUNINGS: dict[str, dict[str, Tuning]] = {
    "guitar": {
        "E": (40, 45, 50, 55, 59, 64),
        "Eb": (39, 44, 49, 54, 58, 63),
        "D": (38, 43, 48, 53, 57, 62),
        "DropD": (38, 45, 50, 55, 59, 64),
    },
    "bass": {
        "E": (28, 33, 38, 43),
        "Eb": (27, 32, 37, 42),
        "D": (26, 31, 36, 41),
        "DropD": (26, 33, 38, 43),
    },
}

AUTO_TUNING_ORDER = ["E", "DropD", "Eb", "D"]  # D-007


@dataclass(frozen=True)
class NoteEvent:
    """A transcribed note. Times in seconds of the original audio (before lead-in)."""

    onset: float
    offset: float
    midi: int
    velocity: float
    # pitch deviation from the note's nominal pitch in cents, one sample per
    # basic-pitch frame (hop 256/22050 s), starting at onset; may be empty.
    bend_cents: tuple[float, ...] = ()

    def __post_init__(self) -> None:
        if self.onset < 0:
            raise ValueError(f"onset must be >= 0, got {self.onset}")
        if self.offset <= self.onset:
            raise ValueError(f"offset must be > onset, got {self.offset} <= {self.onset}")
        if not 0 <= self.midi <= 127:
            raise ValueError(f"midi must be in 0..127, got {self.midi}")
        if not 0.0 <= self.velocity <= 1.0:
            raise ValueError(f"velocity must be in 0..1, got {self.velocity}")


@dataclass(frozen=True)
class FretNote:
    event: NoteEvent
    string: int  # 0 = lowest string
    fret: int  # 0 = open OR capo fret (D-008)


@dataclass(frozen=True)
class BeatGrid:
    beats: tuple[float, ...]  # seconds, strictly increasing, covers the whole audio
    downbeats: tuple[int, ...]  # indices into beats
    ts: tuple[int, int] = (4, 4)
    unsteady: bool = False  # D-006 warning flag
    lead_in: float = 0.0  # seconds of silence prepended to the audio (D-006a)


@dataclass(frozen=True)
class Issue:
    code: str  # D-018 codes
    severity: str  # "error" | "warning"
    message: str
    time: float | None


@dataclass(frozen=True)
class Check:
    id: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class VerifyReport:
    ok: bool
    checks: list[Check]


@dataclass(frozen=True)
class BankIds:
    soundbank_id: int
    file_id: int
    sound_id: int
    parent_bus_id: int
    action_id: int


@dataclass(frozen=True)
class BnkIds:
    main: BankIds
    preview: BankIds


@dataclass(frozen=True)
class CleanResult:
    events: list[NoteEvent]
    tuning: Tuning
    dropped: int
    dropped_fraction: float
    warnings: list[str]


@dataclass(frozen=True)
class FretResult:
    groups: list[list[FretNote]]
    total_cost: float
    dropped: int
    warnings: list[str]


@dataclass(frozen=True)
class ArrangementInput:
    xml: Path
    tone: Path  # full tone object JSON (D-023 item 7)
    persistent_id: str
    master_id: int
    route_mask: int  # 1 guitar / 4 bass
    scroll_speed: float = 1.3
    priority: int = 0
    bass_picked: bool = False
    tuning_pitch: float = 440.0


@dataclass(frozen=True)
class Meta:
    artist: str
    title: str
    album: str
    year: int
    dlc_key: str
    art: Path | None
    preview_start: float
    arrangement_name: str  # "Lead" (guitar) | "Bass"
    version: str = "1"
    artist_sort: str = ""  # "" = the plain value (D-025 item 14)
    title_sort: str = ""
    album_sort: str = ""
    builder_version: str = "a2rs <version>"
    author: str = "a2rs"
    app_id: int = 248750


@dataclass(frozen=True)
class Project:
    meta: Meta
    arrangements: list[ArrangementInput]
    wem_main: Path
    wem_preview: Path
    volume_main: float  # D-019; volume_preview = volume_main when there is no preview WAV
    volume_preview: float


@dataclass(frozen=True)
class ParsedXml:
    """D-028 item 13: chart time, grid.lead_in = 0.0."""

    groups: list[list[FretNote]]
    grid: BeatGrid
    song_length: float
    tuning: Tuning
    capo: int


@dataclass(frozen=True)
class LeadIn:
    """D-006a result (offset_s = --audio-offset)."""

    pad_s: float
    offset_s: float
    dropped_early: int
    grid: BeatGrid
    events: list[NoteEvent]


@dataclass(frozen=True)
class TranscribeParams:
    """a2rs/params.json, schema in plan/SCHEMAS.md; frequency range is NOT stored (derived, D-005)."""

    onset_threshold: float
    frame_threshold: float
    minimum_note_length_ms: float
    melodia_trick: bool = True
    multiple_pitch_bends: bool = True
