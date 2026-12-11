# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-012: fretted span <= max_span for every chord; all frets in {0} U [capo+1, max_fret].

Req: D-008.
"""

from a2rs import fretmap
from a2rs.types import NoteEvent

GUITAR = (40, 45, 50, 55, 59, 64)


def _n(midi, onset=0.0):
    return NoteEvent(onset=onset, offset=onset + 0.4, midi=midi, velocity=0.6)


def test_T012_span_and_fret_range():
    groups = [[_n(45)], [_n(50, 0.5), _n(55, 0.5)], [_n(52, 1.0), _n(59, 1.0), _n(64, 1.0)]]
    for capo in (0, 2):
        result = fretmap.solve(groups, GUITAR, 22, capo=capo)
        for group in result.groups:
            fretted = [fn.fret for fn in group if fn.fret >= 1]
            if fretted:
                assert max(fretted) - min(fretted) <= fretmap.MAX_SPAN
            for fn in group:
                if fn.fret == 0:
                    continue
                assert capo + 1 <= fn.fret <= 22
