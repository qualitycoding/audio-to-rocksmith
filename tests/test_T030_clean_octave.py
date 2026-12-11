# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-030: clean bass octave suppression: removes the +12 ghost when overlap >= 70 %
and weaker; keeps genuine octave doubles (overlap < 70 %).

Req: D-007; Claim: C-006.
"""

from a2rs import clean
from a2rs.types import NoteEvent, TranscribeParams

BASS = (28, 33, 38, 43)
PARAMS = TranscribeParams(onset_threshold=0.5, frame_threshold=0.3, minimum_note_length_ms=80)


def _n(onset, offset, midi, velocity=0.6):
    return NoteEvent(onset=onset, offset=offset, midi=midi, velocity=velocity)


def test_T030_ghost_removed():
    low = _n(1.0, 2.0, 40, velocity=0.9)
    ghost = _n(1.0, 2.0, 52, velocity=0.4)  # fully overlapping, weaker
    result = clean.run([low, ghost], "bass", BASS, 22, 0, False, PARAMS)
    assert [e.midi for e in result.events] == [40]
    assert result.dropped == 1


def test_T030_genuine_double_kept():
    low = _n(1.0, 2.0, 40, velocity=0.9)
    double = _n(1.6, 2.0, 52, velocity=0.6)  # 40 % overlap
    result = clean.run([low, double], "bass", BASS, 22, 0, False, PARAMS)
    assert {e.midi for e in result.events} == {40, 52}
    assert result.dropped == 0
