# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-015: capo=2 -> every fret in {0} U [3, max]; a note on the open string at
pitch tuning+2 is fret 0.

Req: D-008.
"""

from a2rs import fretmap
from a2rs.types import NoteEvent

GUITAR = (40, 45, 50, 55, 59, 64)


def test_T015_capo_fret_domain():
    notes = [
        NoteEvent(onset=i * 0.5, offset=i * 0.5 + 0.4, midi=m, velocity=0.6)
        for i, m in enumerate([42, 47, 52, 57, 61, 66])  # all sound tuning+2
    ]
    result = fretmap.solve([notes], GUITAR, 22, capo=2)
    for group in result.groups:
        for fn in group:
            assert fn.fret == 0 or 3 <= fn.fret <= 22
