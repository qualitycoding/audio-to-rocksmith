# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-077: in every produced package: each BNK's DIDX file ID = its WEM entry name;
manifest SongBank/PreviewBankPath name existing BNK entries; main bank HIRC event ID
= wwise_hash("Play_<DLCKey>"), preview bank = the preview event name; main and preview
file and bank IDs are all distinct.

Req: D-010a, R-142; Decision: D-027 item 6.
"""

import json
from pathlib import Path

import pytest

from tests.helpers import bnk, wwise_hash

CASES = ["flat_guitar", "flat_bass", "flat_capo2"]


@pytest.mark.parametrize("case", CASES)
def test_T077_oracle_banks(case: str):
    case_dir = Path(__file__).parent / "oracle" / "package" / case
    ids = json.loads((case_dir / "ids.json").read_text())["banks"]
    key = json.loads((case_dir / "project.json").read_text())["meta"]["dlc_key"]
    manifest = json.loads(next((case_dir / "manifests").glob("*/*.json")).read_text())

    all_ids: list[int] = []
    for which, suffix in (("main", ""), ("preview", "_preview")):
        entry = f"song_{key.lower()}{suffix}.bnk"
        parsed = bnk.parse((case_dir / "audio" / "windows" / entry).read_bytes())
        bank = ids[f"audio/windows/{entry}"]
        # DIDX file ID = WEM entry name
        assert [(d[0]) for d in parsed["didx"]] == bank["didx"]
        wem_name = f"{bank['didx'][0]}.wem"
        assert (case_dir / "audio" / "windows" / wem_name).exists()
        # HIRC: one event (type 4) named per wwise_hash; sound (2), action (3)
        # and parent bus (7) ids recorded by extract_ids.py; soundbank_id from BKHD
        events = [o for o in parsed["hirc"]["objects"] if o["type"] == 4]
        assert len(events) == 1
        expected = (wwise_hash.main_event_id(key) if which == "main"
                    else wwise_hash.preview_event_id(key))
        assert events[0]["id"] == expected
        for t in ("2", "3", "7"):
            assert [o["id"] for o in parsed["hirc"]["objects"] if o["type"] == int(t)] == bank["hirc"][t]
        # parent bus (7) is the shared master bus, identical in both banks
        all_ids += [parsed["bkhd"]["soundbank_id"], *bank["didx"],
                    *bank["hirc"]["2"], *bank["hirc"]["3"]]

    # manifest bank paths (nested under Entries/<persistent-id>/Attributes)
    entry = next(iter(manifest["Entries"].values()))
    attrs = entry["Attributes"]
    assert (case_dir / "audio" / "windows" / Path(attrs["SongBank"]).name).exists()
    assert (case_dir / "audio" / "windows" / Path(attrs["PreviewBankPath"]).name).exists()

    # all distinct
    assert len(all_ids) == len(set(all_ids))
