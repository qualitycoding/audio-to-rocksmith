# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-031: clean merge rule (gap < 30 ms same pitch) and min-duration rule, applied
in the D-007 order (merge -> min duration -> octave suppression -> range).

Req: D-007.
"""

from a2rs import clean
from a2rs.types import NoteEvent, TranscribeParams

GUITAR = (40, 45, 50, 55, 59, 64)
PARAMS = TranscribeParams(onset_threshold=0.5, frame_threshold=0.3, minimum_note_length_ms=58)


def _n(onset, offset, midi, velocity=0.6):
    return NoteEvent(onset=onset, offset=offset, midi=midi, velocity=velocity)


def test_T031_merge_gap_under_30ms():
    a = _n(1.0, 1.29, 60)
    b = _n(1.30, 1.6, 60)  # gap 10 ms < 30 ms
    result = clean.run([a, b], "guitar", GUITAR, 22, 0, False, PARAMS)
    assert len(result.events) == 1
    assert result.events[0].onset == 1.0
    assert result.events[0].offset == 1.6


def test_T031_min_duration_dropped():
    short = _n(1.0, 1.03, 60)  # 30 ms < 58 ms
    long = _n(2.0, 2.5, 62)
    result = clean.run([short, long], "guitar", GUITAR, 22, 0, False, PARAMS)
    assert [e.midi for e in result.events] == [62]
