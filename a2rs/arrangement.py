"""a2rs.arrangement — interface stub (D-002). Implemented in S-016/S-017."""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET

from .types import BeatGrid, FretNote, Meta, ParsedXml, Tuning


def build(
    fretted: list[list[FretNote]],
    grid: BeatGrid,
    tuning: Tuning,
    capo: int,
    meta: Meta,
    song_length: float,
    max_fret: int = 22,
    tone_key: str = "Tone_A",
) -> ET.Element:
    """D-009; writes one <tones> entry tone_key and tonebase = tone_key (D-023 item 16)."""
    raise NotImplementedError


def parse_arrangement(xml: Path) -> ParsedXml:
    """D-028 item 13: chart time, grid.lead_in = 0.0."""
    raise NotImplementedError


def parse_fretnotes(xml: Path) -> list[FretNote]:
    """flattened parse_arrangement(xml).groups (D-026 item 3)."""
    raise NotImplementedError


def default_tone(instrument: str, dlc_key: str) -> dict:
    """D-026 item 14; Key = <dlc_key lower>_<guitar|bass>."""
    raise NotImplementedError


def write_tone(path: Path, tone: dict) -> None:
    """D-026 item 14."""
    raise NotImplementedError
