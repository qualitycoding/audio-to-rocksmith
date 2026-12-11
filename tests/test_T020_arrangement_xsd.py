# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-020: arrangement.build output validates against tests/schema/instrumental.xsd.

Req: C-008; Decision: D-002, SC-2.
"""

from pathlib import Path

from a2rs import arrangement
from a2rs.types import BeatGrid, FretNote, Meta, NoteEvent


def _meta():
    return Meta(
        artist="a2rs", title="t", album="a", year=2026, dlc_key="A2RTXTIT00000000",
        art=None, preview_start=1.0, arrangement_name="Lead",
    )


def _grid():
    return BeatGrid(beats=tuple(i * 0.5 for i in range(20)), downbeats=tuple(range(0, 20, 4)))


def _group(midis):
    return [FretNote(NoteEvent(onset=2.0 + i * 0.01, offset=2.4, midi=m, velocity=0.6), i, m - 40)
            for i, m in enumerate(midis)]


def test_T020_validates_against_xsd(tmp_path: Path):
    from lxml import etree

    xsd = etree.XMLSchema(etree.parse(str(Path(__file__).parent / "schema" / "instrumental.xsd")))
    xml = arrangement.build([_group([45, 52])], _grid(), (40, 45, 50, 55, 59, 64), 0, _meta(), 10.0)
    xsd.assertValid(etree.fromstring(etree.tostring(xml)))
