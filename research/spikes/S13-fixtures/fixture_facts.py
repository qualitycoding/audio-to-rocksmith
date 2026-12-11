"""Spike S13 (fixtures) — per-fixture facts for T-026 (D-025 item 8, D-026 item 6).

For each upstream fixture XML: max_fret (max fret of non-ignored notes/chord templates,
at least the D-018 default 22 when lower), capo, ignore_count, notes_outside_anchor
(fretted notes outside their active anchor window), monotone (note times non-decreasing
and ebeats increasing). Output: tests/fixtures/generated/fixture_facts.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
from helpers import paths  # noqa: E402

FIXTURES = ["fix_instrumental", "fix_instrumental_capo", "arr_lead_RS2", "arr_bass_RS2"]


def facts(path: Path) -> dict:
    root = ET.parse(path).getroot()
    capo = int(root.findtext("capo") or root.get("capo") or 0)
    max_fret = 0
    ignore_count = 0
    times = []
    for level in root.findall("levels/level"):
        for note in level.findall("notes/note"):
            times.append(float(note.get("time", "0")))
            if note.get("ignore") == "1":
                ignore_count += 1
                continue
            max_fret = max(max_fret, int(note.get("fret", "0")))
        for chord in level.findall("chords/chord"):
            times.append(float(chord.get("time", "0")))
    for tpl in root.findall("chordTemplates/chordTemplate"):
        for i in range(6):
            f = tpl.get(f"fret{i}")
            s = tpl.get(f"string{i}")
            if f is not None and s is not None and f != "-1" and s != "-1" and tpl.get("ignore") != "1":
                max_fret = max(max_fret, int(f))
    anchors = [(float(a.get("time")), int(a.get("fret")), int(float(a.get("width"))))
               for a in root.findall("levels/level/anchors/anchor")]
    outside = 0
    for level in root.findall("levels/level"):
        for note in level.findall("notes/note"):
            if note.get("ignore") == "1":
                continue
            t, fret = float(note.get("time", "0")), int(note.get("fret", "0"))
            active = [a for a in anchors if a[0] <= t + 1e-9]
            if active:
                _, afret, awidth = active[-1]
                if fret >= 1 and not (afret <= fret <= afret + awidth - 1):
                    outside += 1
    ebeats = [float(e.get("time", "0")) for e in root.findall("ebeats/ebeat")]
    monotone = all(b >= a for a, b in zip(times, times[1:])) and all(b > a for a, b in zip(ebeats, ebeats[1:]))
    return {
        "max_fret": max(22, max_fret),
        "capo": capo,
        "ignore_count": ignore_count,
        "notes_outside_anchor": outside,
        "monotone": monotone,
    }


def main() -> None:
    out = {name: facts(paths.resolve(name)) for name in FIXTURES}
    dest = ROOT / "tests" / "fixtures" / "generated" / "fixture_facts.json"
    dest.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
