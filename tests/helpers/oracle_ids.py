# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Load the per-case oracle bank IDs as a BnkIds (D-023 item 6, T-066/T-061).

ids.json (tools/gen_oracles/extract_ids.py) is keyed by BNK entry path; the
soundbank_id comes from the oracle BKHD chunk, file_id from DIDX, and the
sound (2), action (3) and parent-bus (7) ids from the HIRC objects.
"""

from __future__ import annotations

import json
import struct
from pathlib import Path

from a2rs.types import BankIds, BnkIds

from tests.helpers import bnk

_ORACLE = Path(__file__).resolve().parent.parent / "oracle"


def _sound_parent_bus_id(data: bytes) -> int:
    """Internal parent bus id of the HIRC type-2 sound object, body offset 19 (4-byte LE).

    This field is uncaptured System.Random output inside the oracle's sound object
    (DEV-033); the actor-mixer (type 7) id is a deterministic constant instead.
    """
    pos = 0
    while pos + 8 <= len(data):
        magic = data[pos : pos + 4]
        (length,) = struct.unpack_from("<I", data, pos + 4)
        payload = data[pos + 8 : pos + 8 + length]
        if magic == b"HIRC":
            p = 4
            while p + 9 <= len(payload):
                type_id = payload[p]
                (obj_len,) = struct.unpack_from("<I", payload, p + 1)
                body = payload[p + 9 : p + 5 + obj_len]  # skip 4-byte object id
                if type_id == 2 and len(body) >= 23:
                    return struct.unpack_from("<I", body, 19)[0]
                p += 5 + obj_len
        pos += 8 + length
    raise ValueError("no HIRC type-2 sound object found in oracle BNK")


def load_bnk_ids(case: str) -> BnkIds:
    case_dir = _ORACLE / "package" / case
    data = json.loads((case_dir / "ids.json").read_text())["banks"]

    def bank_ids(entry: str) -> BankIds:
        rec = data[f"audio/windows/{entry}"]
        raw = (case_dir / "audio" / "windows" / entry).read_bytes()
        parsed = bnk.parse(raw)
        return BankIds(
            soundbank_id=parsed["bkhd"]["soundbank_id"],
            file_id=rec["didx"][0],
            sound_id=rec["hirc"]["2"][0],
            parent_bus_id=_sound_parent_bus_id(raw),
            action_id=rec["hirc"]["3"][0],
        )

    key = json.loads((case_dir / "project.json").read_text())["meta"]["dlc_key"].lower()
    return BnkIds(main=bank_ids(f"song_{key}.bnk"), preview=bank_ids(f"song_{key}_preview.bnk"))
