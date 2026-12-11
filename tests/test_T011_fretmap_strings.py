# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-011: no two notes of a chord share a string.

Req: D-008.
"""

from a2rs import fretmap
from a2rs.types import NoteEvent

GUITAR = (40, 45, 50, 55, 59, 64)


def _n(midi, onset=0.0):
    return NoteEvent(onset=onset, offset=onset + 0.4, midi=midi, velocity=0.6)


def test_T011_distinct_strings():
    chord = [_n(45), _n(52), _n(59), _n(64)]
    result = fretmap.solve([chord], GUITAR, 22)
    strings = [fn.string for fn in result.groups[0]]
    assert len(strings) == len(set(strings))
