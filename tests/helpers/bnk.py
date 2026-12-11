# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Minimal Wwise soundbank (BNK) parser (D-023 item 1; T-066/T-077)."""

from __future__ import annotations

import struct


def parse(data: bytes) -> dict:
    """Parse BNK chunks -> {"bkhd": {...}, "didx": [...], "hirc": {...}, ...}.

    Layout (SoundBank.fs / Wwise 2013+): 4-byte chunk magic + uint32 length +
    payload. BKHD: soundbank id at offset 4 of its payload. DIDX: 12-byte
    records (file id, offset, length). HIRC: uint32 object count, then objects
    (int8 type, uint32 length incl. 4-byte id, uint32 id, body).
    """
    out: dict = {"chunks": []}
    pos = 0
    while pos + 8 <= len(data):
        magic = data[pos : pos + 4].decode("ascii", errors="replace")
        (length,) = struct.unpack_from("<I", data, pos + 4)
        payload = data[pos + 8 : pos + 8 + length]
        out["chunks"].append(magic)
        if magic == "BKHD" and len(payload) >= 8:
            (soundbank_id,) = struct.unpack_from("<I", payload, 4)
            out["bkhd"] = {"soundbank_id": soundbank_id}
        elif magic == "DIDX":
            out["didx"] = [
                struct.unpack_from("<III", payload, i)
                for i in range(0, len(payload) - 11, 12)
            ]
        elif magic == "HIRC" and len(payload) >= 4:
            (count,) = struct.unpack_from("<I", payload, 0)
            objects = []
            p = 4
            for _ in range(count):
                if p + 9 > len(payload):
                    break
                type_id = payload[p]
                (obj_len, obj_id) = struct.unpack_from("<II", payload, p + 1)
                objects.append({"type": type_id, "id": obj_id, "length": obj_len})
                p += 5 + obj_len
            out["hirc"] = {"count": count, "objects": objects}
        pos += 8 + length
    return out
