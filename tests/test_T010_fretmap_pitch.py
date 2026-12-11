# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-010: for every FretNote with fret >= 1, tuning[string] + fret == midi;
with fret == 0 under a capo, tuning[string] + capo == midi.

Req: D-008.
"""

from a2rs import fretmap
from a2rs.types import NoteEvent

GUITAR = (40, 45, 50, 55, 59, 64)


def _n(midi, onset=0.0):
    return NoteEvent(onset=onset, offset=onset + 0.4, midi=midi, velocity=0.6)


def test_T010_pitch_identity_fretted():
    result = fretmap.solve([[_n(45)], [_n(50)], [_n(64, 1.0)]], GUITAR, 22)
    for group in result.groups:
        for fn in group:
            if fn.fret >= 1:
                assert GUITAR[fn.string] + fn.fret == fn.event.midi, (fn.string, fn.fret)


def test_T010_capo_open_string():
    """A note on the open string at pitch tuning+2 with capo=2 is written fret 0."""
    result = fretmap.solve([[_n(42)]], GUITAR, 22, capo=2)
    fn = result.groups[0][0]
    assert fn.fret == 0
    assert GUITAR[fn.string] + 2 == fn.event.midi
