#!/usr/bin/env python3
"""Extract the generated bank IDs from an unpacked oracle package (S-005).

Writes per-case `ids.json` (D-023 item 6) with the DIDX file IDs and HIRC
object IDs of every `.bnk` entry, so the frozen tests can inject the exact
IDs (T-066) and check the wwise_hash event naming (T-077). Pure stdlib.

Usage: extract_ids.py <package-case-dir> <dlc-key>
"""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path


def chunks(data: bytes):
    pos = 12  # skip RIFF header
    while pos + 8 <= len(data):
        cid = data[pos : pos + 4]
        (size,) = struct.unpack_from("<I", data, pos + 4)
        yield cid, data[pos + 8 : pos + 8 + size]
        pos += 8 + size + (size & 1)


def parse_bnk(data: bytes) -> dict:
    out: dict = {"didx": [], "hirc": {}}
    for cid, payload in chunks(data):
        if cid == b"DIDX":
            for i in range(0, len(payload) - 11, 12):
                (file_id,) = struct.unpack_from("<I", payload, i)
                out["didx"].append(file_id)
        elif cid == b"HIRC":
            (count,) = struct.unpack_from("<I", payload, 0)
            pos = 4
            for _ in range(count):
                obj_type = payload[pos]
                (block_size, obj_id) = struct.unpack_from("<II", payload, pos + 1)
                out["hirc"].setdefault(str(obj_type), []).append(obj_id)
                pos += 5 + block_size
    return out


def main() -> int:
    case_dir = Path(sys.argv[1])
    dlc_key = sys.argv[2]
    result: dict = {"dlc_key": dlc_key, "banks": {}}
    for bnk in sorted(case_dir.rglob("*.bnk")):
        rel = bnk.relative_to(case_dir).as_posix()
        result["banks"][rel] = parse_bnk(bnk.read_bytes())
    out = case_dir / "ids.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
