# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-021: every fretted note lies within [anchor.fret, anchor.fret + width - 1];
a span-4 chord yields width 5.

Req: D-009 (D-023 item 17 anchor span rule).
"""

from a2rs import arrangement
from a2rs.types import BeatGrid, FretNote, Meta, NoteEvent


def _meta():
    return Meta(artist="a", title="t", album="a", year=2026, dlc_key="A2RTXTIT00000000",
                art=None, preview_start=1.0, arrangement_name="Lead")


def _fn(midi, string, fret, onset):
    return FretNote(NoteEvent(onset=onset, offset=onset + 0.4, midi=midi, velocity=0.6), string, fret)


def _anchors(xml):
    return [(float(a.get("time")), int(a.get("fret")), int(a.get("width"))) for a in xml.findall("levels/level/anchors/anchor")]


def test_T021_notes_within_anchor_window():
    grid = BeatGrid(beats=tuple(i * 0.5 for i in range(40)), downbeats=tuple(range(0, 40, 4)))
    groups = [[_fn(50, 2, 10, 2.0)], [_fn(52, 2, 12, 3.0)], [_fn(47, 1, 7, 4.0)]]
    xml = arrangement.build(groups, grid, (40, 45, 50, 55, 59, 64), 0, _meta(), 20.0)
    anchors = _anchors(xml)
    assert anchors
    for a in xml.findall("levels/level/notes/note") + xml.findall("levels/level/chords/chord"):
        t = float(a.get("time"))
        fret = int(a.get("fret", "1"))
        active = [an for an in anchors if an[0] <= t + 1e-9]
        _, afret, awidth = active[-1]
        assert afret <= fret <= afret + awidth - 1


def test_T021_span4_chord_width5():
    grid = BeatGrid(beats=tuple(i * 0.5 for i in range(40)), downbeats=tuple(range(0, 40, 4)))
    groups = [[_fn(45, 0, 5, 2.0), _fn(52, 1, 7, 2.0), _fn(59, 2, 9, 2.0), _fn(64, 3, 9, 2.0)]]  # span 4
    xml = arrangement.build(groups, grid, (40, 45, 50, 55, 59, 64), 0, _meta(), 20.0)
    assert any(w == 5 for _, _, w in _anchors(xml))
