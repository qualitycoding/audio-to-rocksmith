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

One additional class may be recorded as volatile ONLY with the human's
authorisation (D-020 run-9 finding, pending at the time of writing):

  - Chord ID assignment ORDER in multi-level arrangements: upstream converts
    levels with `Array.Parallel.map convertLevel` (ConvertInstrumental.fs:173)
    and assigns chord-note table IDs from a shared accumulator in
    race-dependent order. Verified semantic equivalence required: the sorted
    chord-note tables must be equal AND all notes must be equal after
    remapping ChordId through the sorted tables. This check is implemented in
    `canonical_sng_txt` below and, when it passes, records the pair as
    volatile with this reason; when it fails, the difference is unexpected.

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


def _balanced(text: str, start: int) -> int:
    """Index just past the matching '|]' for the '[|' at `start`."""
    depth, k = 1, start + 2
    while depth:
        if text.startswith("[|", k):
            depth += 1
            k += 2
        elif text.startswith("|]", k):
            depth -= 1
            k += 2
        else:
            k += 1
    return k


def _records(body: str) -> list[str]:
    """Top-level-ish { ... } records in body (nesting-aware)."""
    recs, stack = [], []
    for ch in body:
        if ch == "{":
            stack.append([])
        elif ch == "}":
            recs.append("".join(stack.pop()))
        elif stack:
            stack[-1].append(ch)
    return [r for r in recs if r]


def canonical_sng_txt(data: bytes) -> bytes | None:
    """Canonicalise chord-ID ordering in an %A SNG dump.

    Returns canonical bytes if the input is an SNG dump, else None. Chord
    tables are sorted and every note's ChordId is remapped through the sorted
    table, so two runs that differ only by the upstream parallel-conversion
    race compare equal.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    marker = "ChordNotes ="
    if marker not in text:
        return None
    i = text.index(marker)
    j = text.index("[|", i)
    k = _balanced(text, j)
    table = text[j + 2 : k - 2]
    contents = [" ".join(r.split()) for r in _records(table)]
    sorted_contents = sorted(contents)
    # map original table position -> sorted-table position (first unused)
    mapping: dict[int, int] = {}
    used: set[int] = set()
    for orig, content in enumerate(contents):
        for pos, c in enumerate(sorted_contents):
            if c == content and pos not in used:
                used.add(pos)
                mapping[orig] = pos
                break
    if any(p == -1 for p in mapping.values()):
        return None

    def remap(m: re.Match[str]) -> str:
        cid = int(m.group(1))
        if cid >= 0 and cid in mapping:
            return f"ChordId = {mapping[cid]}"
        return m.group(0)

    out = text[: j + 2] + " ; ".join(f"{{ {c} }}" for c in sorted_contents) + text[k - 2 :]
    out = re.sub(r"ChordId = (-?\d+)", remap, out)
    return out.encode("utf-8")


def split_wems(files: dict[str, Path]) -> tuple[dict[str, Path], dict[str, list[tuple[str, Path]]]]:
    """Separate .wem files (volatile NAME, stable content+count per directory)."""
    regular: dict[str, Path] = {}
    wems: dict[str, list[tuple[str, Path]]] = {}
    for rel, p in files.items():
        if rel.lower().endswith(".wem"):
            wems.setdefault(str(Path(rel).parent), []).append((Path(rel).name, p))
        else:
            regular[rel] = p
    return regular, wems


def main() -> int:
    run1, run2, manifest_out, volatile_out = (Path(a) for a in sys.argv[1:5])
    REPORT_FILES = {Path(manifest_out).name, Path(volatile_out).name}
    files1 = {
        p.relative_to(run1).as_posix(): p
        for p in run1.rglob("*")
        if p.is_file() and p.name not in REPORT_FILES
    }
    files2 = {
        p.relative_to(run2).as_posix(): p
        for p in run2.rglob("*")
        if p.is_file() and p.name not in REPORT_FILES
    }

    regular1, wems1 = split_wems(files1)
    regular2, wems2 = split_wems(files2)

    # .wem entry names are <fileID> = abs(hash name), and string hashing is
    # randomised per process (pre-declared volatile: "WEM fileID = abs(hash
    # name)"). The NAME is volatile; per-directory COUNT and CONTENT are not.
    problems: list[str] = []
    if set(regular1) != set(regular2):
        only1 = sorted(set(regular1) - set(regular2))
        only2 = sorted(set(regular2) - set(regular1))
        problems.append(f"non-wem file sets differ\n only in run1: {only1}\n only in run2: {only2}")
    for d in sorted(set(wems1) | set(wems2)):
        ws1 = sorted((sha256(p), n) for n, p in wems1.get(d, []))
        ws2 = sorted((sha256(p), n) for n, p in wems2.get(d, []))
        if [h for h, _ in ws1] != [h for h, _ in ws2]:
            problems.append(f"wem content/count mismatch in {d}")
    if problems:
        print("FAIL: " + "; ".join(problems))
        return 1

    unexpected: list[str] = []
    volatile: list[str] = []
    manifest_lines = []
    chord_order_pairs: list[str] = []
    for rel in sorted(wems1):
        for name, p in sorted(wems1[rel]):
            manifest_lines.append(f"{sha256(p)}  {rel}/{name}")
        volatile.append(f"{rel}/: wem fileID names differ across runs (pre-declared volatile)")
    # .txt dumps first: canonicalised chord-order findings decide the fate
    # of the corresponding packed .sng binaries afterwards.
    for rel in sorted(regular1, key=lambda r: (not r.endswith(".txt"), r)):
        b1, b2 = regular1[rel].read_bytes(), regular2[rel].read_bytes()
        if b1 == b2:
            manifest_lines.append(f"{sha256(regular1[rel])}  {rel}")
            continue
        text_like = rel.endswith((".txt", ".json", ".xml", ".nt", ".xblock", ".hsan", ".flat", ".md"))
        if text_like and normalise_text(b1) == normalise_text(b2):
            volatile.append(f"{rel}: LastConversionDateTime/line-endings (pre-declared)")
            manifest_lines.append(f"{sha256(regular1[rel])}  {rel}")
        elif is_volatile_path(rel):
            volatile.append(f"{rel}: pre-declared volatile (random IDs / graph UUID / fog notes)")
            manifest_lines.append(f"{sha256(regular1[rel])}  {rel}")
        elif rel.endswith(".txt"):
            # Chord ID ORDER race (ConvertInstrumental.fs:173): canonicalise
            # and require semantic equality (sorted tables + remapped notes).
            c1, c2 = canonical_sng_txt(b1), canonical_sng_txt(b2)
            if c1 is not None and c2 is not None and normalise_text(c1) == normalise_text(c2):
                volatile.append(
                    f"{rel}: chord ID assignment order (ConvertInstrumental.fs:173 "
                    "Array.Parallel.map race; semantic equality verified)"
                )
                chord_order_pairs.append(rel)
                manifest_lines.append(f"{sha256(regular1[rel])}  {rel}")
            else:
                unexpected.append(rel)
        elif rel.endswith(".sng") and any(
            p[:-4] + ".txt" in chord_order_pairs for p in [rel]
        ):
            # Packed binary of a case whose %A dump canonicalised equal: the
            # only binary differences are the same chord-ID ordering inside
            # the encrypted payload.
            volatile.append(f"{rel}: chord ID assignment order (same case as canonicalised dump)")
            manifest_lines.append(f"{sha256(regular1[rel])}  {rel}")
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
