# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-064: first and last note times in the SNG within 1 ms of the XML.

Req: SC-3.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

from a2rs.sng import from_xml

CASES = ["flat_guitar", "flat_bass", "flat_capo2"]


def test_T064_note_times_match():
    for case in CASES:
        xml_root = ET.parse(Path(__file__).parent / "oracle" / "xml" / f"{case}.xml").getroot()
        song = from_xml(xml_root)
        levels = song["levels"] if isinstance(song, dict) else song.levels
        top = max(levels, key=lambda l: len(l["notes"]) if isinstance(l, dict) else len(l.notes))
        sng_notes = top["notes"] if isinstance(top, dict) else top.notes
        xml_notes = xml_root.findall("levels/level/notes/note")
        first_xml = min(float(n.get("time")) for n in xml_notes)
        last_xml = max(float(n.get("time")) + float(n.get("sustain", "0")) for n in xml_notes)
        first_sng = min(n["time"] if isinstance(n, dict) else n.time for n in sng_notes)
        last_sng = max((n["time"] if isinstance(n, dict) else n.time) +
                       (n["sustain"] if isinstance(n, dict) else n.sustain) for n in sng_notes)
        assert abs(first_sng - first_xml) <= 0.001
        assert abs(last_sng - last_xml) <= 0.001
