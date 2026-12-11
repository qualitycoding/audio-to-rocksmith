# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-022: every chord references an existing chordTemplate; handShapes cover chord times.

Req: D-009.
"""

from a2rs import arrangement
from a2rs.types import BeatGrid, FretNote, Meta, NoteEvent


def _meta():
    return Meta(artist="a", title="t", album="a", year=2026, dlc_key="A2RTXTIT00000000",
                art=None, preview_start=1.0, arrangement_name="Lead")


def test_T022_chord_templates_and_handshapes():
    grid = BeatGrid(beats=tuple(i * 0.5 for i in range(40)), downbeats=tuple(range(0, 40, 4)))
    groups = [
        [FretNote(NoteEvent(onset=2.0, offset=2.4, midi=45, velocity=0.6), 0, 5),
         FretNote(NoteEvent(onset=2.0, offset=2.4, midi=52, velocity=0.6), 1, 7)],
        [FretNote(NoteEvent(onset=4.0, offset=4.4, midi=45, velocity=0.6), 0, 5),
         FretNote(NoteEvent(onset=4.0, offset=4.4, midi=52, velocity=0.6), 1, 7)],
    ]
    xml = arrangement.build(groups, grid, (40, 45, 50, 55, 59, 64), 0, _meta(), 20.0)
    template_ids = {t.get("chordId") for t in xml.findall("chordTemplates/chordTemplate")}
    for chord in xml.findall("levels/level/chords/chord"):
        assert chord.get("chordId") in template_ids
    for chord in xml.findall("levels/level/chords/chord"):
        t = float(chord.get("time"))
        assert any(float(h.get("startTime")) <= t <= float(h.get("endTime"))
                   for h in xml.findall("levels/level/handShapes/handShape"))
