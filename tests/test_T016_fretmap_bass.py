# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-016: bass tuning (28,33,38,43), 4 strings: notes map correctly.

Req: A-001.
"""

from a2rs import fretmap
from a2rs.types import NoteEvent

BASS = (28, 33, 38, 43)


def test_T016_bass_tuning():
    notes = [
        NoteEvent(onset=i * 0.5, offset=i * 0.5 + 0.4, midi=m, velocity=0.6)
        for i, m in enumerate([28, 33, 38, 43])
    ]
    result = fretmap.solve([notes], BASS, 22)
    assert len(result.groups) == 4
    for group in result.groups:
        for fn in group:
            assert BASS[fn.string] + fn.fret == fn.event.midi
            assert fn.string < 4
