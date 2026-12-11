# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-014: an infeasible chord (7 notes on 6 strings) drops the highest note and
reports the drop count.

Req: D-008.
"""

from a2rs import fretmap
from a2rs.types import NoteEvent

GUITAR = (40, 45, 50, 55, 59, 64)


def test_T014_infeasible_drops_highest():
    notes = [
        NoteEvent(onset=0.0, offset=0.4, midi=m, velocity=0.6)
        for m in [40, 45, 50, 55, 59, 64, 76]  # 7 notes, 6 strings
    ]
    result = fretmap.solve([notes], GUITAR, 22)
    assert result.dropped == 1
    kept_midis = sorted(fn.event.midi for group in result.groups for fn in group)
    assert 76 not in kept_midis
    assert len(kept_midis) == 6
