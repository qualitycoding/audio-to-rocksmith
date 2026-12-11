# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Instrumental XML reader helper (D-023 item 1; T-024).

read_fretnotes returns the XML-representable fields only:
(onset, offset, string, fret, midi) — velocity and bend_cents are not compared.
MIDI = open-string MIDI of the instrument + <tuning> offset + fret, with the D-008
capo rule (a capo'd open string is written fret 0 and sounds tuning[string] + capo).
"""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

_OPEN_STRINGS = {
    "true": (28, 33, 38, 43),  # pathBass
    "false": (40, 45, 50, 55, 59, 64),  # pathLead/pathRhythm standard
}


def _tuning_offsets(root: ET.Element) -> tuple[int, ...]:
    el = root.find("tuning")
    if el is None:
        return ()
    return tuple(int(v) for v in (el.get("string0"), el.get("string1"), el.get("string2"),
                                  el.get("string3"), el.get("string4"), el.get("string5"))
                   if v is not None)


def _midi(open_strings: tuple[int, ...], offsets: tuple[int, ...], string: int, fret: int, capo: int) -> int:
    # D-008: pitch = tuning[string] + capo for a capo'd open string (fret 0),
    # else tuning[string] + fret (frets are absolute; fretted notes are above the capo).
    base = open_strings[string] + (offsets[string] if string < len(offsets) else 0)
    return base + (capo if (capo > 0 and fret == 0) else fret)


def read_fretnotes(xml: Path) -> list[tuple[float, float, int, int, int]]:
    """(onset, offset, string, fret, midi) for every note/chord note, document order."""
    root = ET.parse(xml).getroot()
    capo = int(root.findtext("capo") or root.get("capo") or 0)
    is_bass = root.find("arrangementProperties").get("pathBass") == "1" if root.find("arrangementProperties") is not None else False
    open_strings = _OPEN_STRINGS["true" if is_bass else "false"]
    offsets = _tuning_offsets(root)

    def note_tuple(n: ET.Element, string: int, fret: int) -> tuple[float, float, int, int, int]:
        onset = float(n.get("time", "0"))
        sustain = float(n.get("sustain", "0"))
        offset = onset + sustain if sustain > 0 else onset + 0.05
        return (onset, offset, string, fret, _midi(open_strings, offsets, string, fret, capo))

    out: list[tuple[float, float, int, int, int]] = []
    level = root.find("levels/level")
    if level is None:
        return out
    for child in list(level):
        if child.tag == "note":
            out.append(note_tuple(child, int(child.get("string", "0")), int(child.get("fret", "0"))))
        elif child.tag == "chord":
            template = root.find(f'chordTemplates/chordTemplate[@chordId="{child.get("chordId")}"]')
            if template is None:
                continue
            for i in range(6):
                f = template.get(f"fret{i}")
                s = template.get(f"string{i}")
                if f is not None and s is not None and f != "-1" and s != "-1":
                    out.append(note_tuple(child, int(s), int(f)))
    return out
