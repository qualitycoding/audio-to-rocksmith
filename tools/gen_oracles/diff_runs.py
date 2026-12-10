#!/usr/bin/env python3
"""Compare two oracle harness runs and emit the manifest + volatile diff (D-020).

Every file must be byte-identical between the two runs except the pre-declared
volatile set (D-020, with F# sources):
  - `LastConversionDateTime` values in any text/JSON/XML output
    (XmlToSng.fs:256, AttributesCreation.fs:411)
  - `.bnk` entries: random bank/sound/bus/action/persistent/master IDs and the
    WEM `fileID = abs(hash name)` (SoundBank.fs:289-291)
  - `*aggregategraph.nt`: graph UUID/LLID (GraphItem.fs:23-24,38)
  - `*showlights.xml`: fog notes (ShowLightGenerator.fs:49-76)
  - line endings in text files (compared after parsing)

Any other difference is a BLOCKED condition (never silently added to the list).

Usage: diff_runs.py <run1-dir> <run2-dir> <manifest-out> <volatile-out>
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

LAST_CONV = re.compile(rb'LastConversionDateTime"?\s*[:=]\s*"[^"]*"')


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_volatile_path(rel: str) -> bool:
    name = rel.lower()
    return (
        name.endswith(".bnk")
        or "aggregategraph" in name
        or ("showlights" in name and name.endswith(".xml"))
    )


def normalise_text(data: bytes) -> bytes:
    # line endings + the pre-declared volatile timestamp field
    data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return LAST_CONV.sub(b'LastConversionDateTime="VOLATILE"', data)


def main() -> int:
    run1, run2, manifest_out, volatile_out = (Path(a) for a in sys.argv[1:5])
    files1 = {p.relative_to(run1).as_posix(): p for p in run1.rglob("*") if p.is_file()}
    files2 = {p.relative_to(run2).as_posix(): p for p in run2.rglob("*") if p.is_file()}

    if set(files1) != set(files2):
        only1 = sorted(set(files1) - set(files2))
        only2 = sorted(set(files2) - set(files1))
        print(f"FAIL: file sets differ\n only in run1: {only1}\n only in run2: {only2}")
        return 1

    unexpected: list[str] = []
    volatile: list[str] = []
    manifest_lines = []
    for rel in sorted(files1):
        b1, b2 = files1[rel].read_bytes(), files2[rel].read_bytes()
        if b1 == b2:
            manifest_lines.append(f"{sha256(files1[rel])}  {rel}")
            continue
        text_like = rel.endswith((".txt", ".json", ".xml", ".nt", ".xblock", ".hsan", ".flat", ".md"))
        if text_like and normalise_text(b1) == normalise_text(b2):
            volatile.append(f"{rel}: LastConversionDateTime/line-endings (pre-declared)")
            manifest_lines.append(f"{sha256(files1[rel])}  {rel}")
        elif is_volatile_path(rel):
            volatile.append(f"{rel}: pre-declared volatile (random IDs / graph UUID / fog notes)")
            manifest_lines.append(f"{sha256(files1[rel])}  {rel}")
        else:
            unexpected.append(rel)

    Path(manifest_out).write_text("\n".join(manifest_lines) + "\n")
    report = {
        "pre_declared": [
            "LastConversionDateTime (XmlToSng.fs:256, AttributesCreation.fs:411)",
            "random bank/sound/bus/action/persistent/master IDs (SoundBank.fs:289-291)",
            "WEM fileID = abs(hash name) (SoundBank.fs:290)",
            "showlight fog notes (ShowLightGenerator.fs:49-76)",
            "aggregate-graph UUID/LLID (GraphItem.fs:23-24,38)",
            "line endings (compared after parsing)",
        ],
        "observed_in_two_run_diff": volatile,
        "unexpected": unexpected,
    }
    Path(volatile_out).write_text(json.dumps(report, indent=2) + "\n")

    if unexpected:
        print(f"FAIL: differences outside the pre-declared volatile set: {unexpected}")
        print("This is a BLOCKED condition per D-020; do not extend the list silently.")
        return 1
    print(f"OK: {len(files1)} files, {len(volatile)} volatile diffs (all pre-declared)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
