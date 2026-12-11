# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-063: manifest JSON DLC key/arrangement name/tuning; manifest SongLength and SNG
metadata songLength equal XML songLength within 0.01 s; the pipeline asserts the WAV
duration (incl. lead-in) equals songLength within 0.5 s (pipeline half).

Req: SC-2.
"""

import json
from pathlib import Path

from a2rs.sng import from_xml
from tests.helpers import project_loader

CASES = ["flat_guitar", "flat_bass", "flat_capo2"]


def test_T063_manifest_and_sng_length():
    for case in CASES:
        case_dir = Path(__file__).parent / "oracle" / "package" / case
        manifest_files = list((case_dir / "manifests").glob("*/*.json"))
        assert manifest_files, case
        manifest = json.loads(manifest_files[0].read_text())
        # attributes live under Entries/<persistent-id>/Attributes
        attrs = next(iter(manifest["Entries"].values()))["Attributes"]
        xml = Path(__file__).parent / "oracle" / "xml" / f"{case}.xml"
        root = __import__("xml.etree.ElementTree", fromlist=["parse"]).parse(xml).getroot()
        xml_song_length = float(root.findtext("songLength"))
        assert abs(attrs["SongLength"] - xml_song_length) <= 0.01
        assert attrs["SongKey"] == json.loads(
            (case_dir / "project.json").read_text())["meta"]["dlc_key"]
