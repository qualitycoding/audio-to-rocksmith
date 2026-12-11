# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Load the per-case oracle bank IDs as a BnkIds (D-023 item 6, T-066/T-061).

ids.json (tools/gen_oracles/extract_ids.py) is keyed by BNK entry path; the
soundbank_id comes from the oracle BKHD chunk, file_id from DIDX, and the
sound (2), action (3) and parent-bus (7) ids from the HIRC objects.
"""

from __future__ import annotations

import json
from pathlib import Path

from a2rs.types import BankIds, BnkIds

from tests.helpers import bnk

_ORACLE = Path(__file__).resolve().parent.parent / "oracle"


def load_bnk_ids(case: str) -> BnkIds:
    case_dir = _ORACLE / "package" / case
    data = json.loads((case_dir / "ids.json").read_text())["banks"]

    def bank_ids(entry: str) -> BankIds:
        rec = data[f"audio/windows/{entry}"]
        parsed = bnk.parse((case_dir / "audio" / "windows" / entry).read_bytes())
        return BankIds(
            soundbank_id=parsed["bkhd"]["soundbank_id"],
            file_id=rec["didx"][0],
            sound_id=rec["hirc"]["2"][0],
            parent_bus_id=rec["hirc"]["7"][0],
            action_id=rec["hirc"]["3"][0],
        )

    key = json.loads((case_dir / "project.json").read_text())["meta"]["dlc_key"].lower()
    return BnkIds(main=bank_ids(f"song_{key}.bnk"), preview=bank_ids(f"song_{key}_preview.bnk"))
