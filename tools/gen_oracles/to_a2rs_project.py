#!/usr/bin/env python3
"""Convert a harness upstream project.json (PascalCase) to a2rs field names.

Writes tests/oracle/package/<case>/project.json as dataclasses.asdict(Project)
with repo-root-relative string paths (D-028 item 23; read by the frozen
tests/helpers/project_loader.py). The PascalCase original stays at
tests/oracle/inputs/<case>/project.json (harness input, S-005).

Usage: python3 tools/gen_oracles/to_a2rs_project.py <case> [<case> ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ARR_NAMES = {0: "Lead", 1: "Rhythm", 2: "Combo", 3: "Bass"}


def convert(case: str) -> dict:
    src = json.loads((ROOT / "tests" / "oracle" / "inputs" / case / "project.json").read_text())
    field = src["Arrangements"][0]["Fields"][0]

    def v(node):
        return node["Value"] if isinstance(node, dict) and "Value" in node else node

    def sort(node):
        return node.get("SortValue", "") if isinstance(node, dict) else ""

    base_tone = field["BaseTone"]
    return {
        "meta": {
            "artist": v(src["ArtistName"]),
            "title": v(src["Title"]),
            "album": v(src["AlbumName"]),
            "year": src["Year"],
            "dlc_key": src["DLCKey"],
            "art": src.get("AlbumArtFile"),
            "preview_start": float(src.get("AudioPreviewStartTime", 0)),
            "arrangement_name": ARR_NAMES[field["Name"]],
            "version": str(src.get("Version", "1")),
            "artist_sort": sort(src["ArtistName"]),
            "title_sort": sort(src["Title"]),
            "album_sort": sort(src["AlbumName"]),
            "builder_version": "a2rs-oracle",
            "author": "a2rs",
            "app_id": 248750,
        },
        "arrangements": [
            {
                "xml": field["XML"],
                "tone": f"tests/oracle/package/{case}/tones/{base_tone}.json",
                "persistent_id": field["PersistentID"],
                "master_id": field["MasterID"],
                "route_mask": field["RouteMask"],
                "scroll_speed": field.get("ScrollSpeed", 1.3),
                "priority": field.get("Priority", 0),
                "bass_picked": field.get("BassPicked", False),
                "tuning_pitch": field.get("TuningPitch", 440.0),
            }
        ],
        "wem_main": src["AudioFile"]["Path"],
        "wem_preview": src["AudioPreviewFile"]["Path"],
        "volume_main": float(src["AudioFile"]["Volume"]),
        "volume_preview": float(src["AudioPreviewFile"]["Volume"]),
    }


def main(argv: list[str]) -> int:
    for case in argv[1:]:
        out = ROOT / "tests" / "oracle" / "package" / case / "project.json"
        out.write_text(json.dumps(convert(case), indent=2) + "\n")
        print("wrote", out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
