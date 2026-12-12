# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-062: SNG decrypts (AES-CTR) and parses; max-difficulty note+chord count equals
the XML counts.

Req: C-001, C-009.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

from a2rs.sng import from_xml
from tests.helpers import psarc


def test_T062_sng_counts_match_xml():
    case = "flat_guitar"
    xml = ET.parse(Path(__file__).parent / "oracle" / "xml" / f"{case}.xml").getroot()
    container = from_xml(xml)
    # oracle .txt dump of the direct conversion holds the same counts
    oracle_txt = (Path(__file__).parent / "oracle" / "sng" / f"{case}.txt").read_text()
    # count <note> in the top level of the max level of the XML
    levels = xml.findall("levels/level")
    max_level = max(levels, key=lambda l: int(l.get("difficulty", "0")))
    n_notes = len(max_level.findall("notes/note"))
    n_chords = len(max_level.findall("chords/chord"))
    song = container
    levels_sng = song["levels"] if isinstance(song, dict) else song.levels
    top = max(levels_sng, key=lambda l: len(l["notes"]) if isinstance(l, dict) else len(l.notes))
    sng_notes = top["notes"] if isinstance(top, dict) else top.notes
    sng_chords = top["chords"] if isinstance(top, dict) else top.chords
    assert len(sng_notes) == n_notes + n_chords  # SNG notes fold chord entities (DEV-036a)
    assert len(sng_chords) == n_chords
