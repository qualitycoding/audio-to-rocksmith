"""a2rs.verify — package verification (S-024; D-021 item 21, D-025 items 13/15).

``run(psarc, xml)`` returns a ``VerifyReport`` with the fixed check ids ``toc``,
``entries``, ``sng_counts``, ``lengths``, ``note_times``, ``banks``, ``key``.
The CLI maps ``ok=False`` to exit 14; corrupt input is reported as a failed
``toc`` check (never raised) so callers can flag the package (T-053c).

Security (D-021): the TOC check enforces the 512 MB caps on *declared* lengths
before any decompression; decompression is per block with a cumulative cap;
user-supplied XML is parsed with ``defusedxml``.
"""

from __future__ import annotations

import io
import json
import struct
import zlib
from dataclasses import dataclass, field
from pathlib import Path

from a2rs.errors import VerifyError

CAP = 512 * 1024 * 1024  # per-entry and cumulative decompressed cap (D-026 item 7)
BLOCK = 64 * 1024

ARC_KEY = bytes.fromhex(
    "C53DB23870A1A2F71CAE64061FDD0E1157309DC85204D4C5BFDF25090DF2572C"
)
ARC_IV = bytes.fromhex("E915AA018FEF71FC508132E4BB4CEB42")
ENTRY_SIZE = 30
_ZLIB_MAGIC = b"\x78"


@dataclass
class Check:
    id: str
    passed: bool
    detail: str = ""


@dataclass
class VerifyReport:
    checks: list[Check] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(c.passed for c in self.checks)

    def check(self, check_id: str) -> Check | None:
        return next((c for c in self.checks if c.id == check_id), None)


def run(psarc: Path, xml: Path | None = None) -> VerifyReport:
    """Verify a built ``_p.psarc``; ``xml`` (optional) enables content checks."""
    psarc = Path(psarc)
    report = VerifyReport()
    try:
        names, content = _read_capped(psarc, report)
    except Exception as exc:  # corrupt/unreadable -> failed toc, never raised
        report.checks.append(Check("toc", False, f"cannot read package: {exc}"))
        for cid in ("entries", "sng_counts", "lengths", "note_times", "banks", "key"):
            report.checks.append(Check(cid, False, "toc failed"))
        return report

    report.checks.append(Check("toc", True, f"{len(names)} entries"))
    _check_entries(names, content, report)
    if xml is not None:
        root = _parse_xml(xml)
        if root is None:
            for cid in ("sng_counts", "lengths", "note_times"):
                report.checks.append(Check(cid, False, f"cannot parse {xml}"))
        else:
            _check_sng_counts(names, content, root, report)
            _check_lengths(names, content, root, report)
            _check_note_times(names, content, root, report)
    else:
        for cid in ("sng_counts", "lengths", "note_times"):
            report.checks.append(Check(cid, True, "no xml given; skipped"))
    _check_banks(names, content, report)
    _check_key(names, content, report)
    return report


# ---------------------------------------------------------------------------
# capped reader (D-025 item 13): declared-length caps before decompressing
# ---------------------------------------------------------------------------

def _read_capped(psarc: Path, report: VerifyReport) -> tuple[list[str], dict[str, bytes]]:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
    try:
        from cryptography.hazmat.decrepit.ciphers.modes import CFB
    except ImportError:  # pragma: no cover
        from cryptography.hazmat.primitives.ciphers.modes import CFB

    data = psarc.read_bytes()
    if len(data) < 32 or data[:4] != b"PSAR":
        raise ValueError("not a PSARC (bad magic)")
    (version,) = struct.unpack_from(">I", data, 4)
    if version != 65540:
        raise ValueError(f"unsupported PSARC version {version}")
    if data[8:12] != b"zlib":
        raise ValueError("unsupported compression (not zlib)")
    (header_size,) = struct.unpack_from(">I", data, 12)
    (entry_size,) = struct.unpack_from(">I", data, 16)
    (n_entries,) = struct.unpack_from(">I", data, 20)
    (block_size,) = struct.unpack_from(">I", data, 24)
    if entry_size != ENTRY_SIZE:
        raise ValueError(f"unexpected TOC entry size {entry_size}")
    if block_size != 65536:
        raise ValueError(f"unexpected block size {block_size}")

    decryptor = Cipher(algorithms.AES(ARC_KEY), CFB(ARC_IV)).decryptor()
    bom = decryptor.update(data[32 : 32 + header_size - 32]) + decryptor.finalize()
    entries = []
    for i in range(n_entries):
        off = i * ENTRY_SIZE
        md5 = bom[off : off + 16]
        zindex = int.from_bytes(bom[off + 16 : off + 20], "big")
        length = int.from_bytes(bom[off + 20 : off + 25], "big")
        offset = int.from_bytes(bom[off + 25 : off + 30], "big")
        entries.append((md5, zindex, length, offset))
    zlen_off = n_entries * ENTRY_SIZE
    zlengths = []
    while zlen_off + 2 <= len(bom):
        zlengths.append(int.from_bytes(bom[zlen_off : zlen_off + 2], "big"))
        zlen_off += 2

    # declared-length caps *before* decompressing anything (T-053c)
    total = 0
    for _, _, length, _ in entries:
        if length > CAP:
            raise ValueError(f"entry declared length {length} exceeds 512 MB cap")
        total += length
        if total > CAP:
            raise ValueError("cumulative declared length exceeds 512 MB cap")

    listing_raw = _decompress_entry(data, entries[0], zlengths, block_size)
    names = listing_raw.decode("utf-8").splitlines()
    if len(names) != n_entries - 1:
        raise ValueError("entry listing mismatch")
    # md5 listing check
    from hashlib import md5 as _md5
    for name, (md5, _, _, _) in zip(names, entries[1:]):
        if _md5(name.encode()).digest() != md5:
            raise ValueError(f"entry name hash mismatch: {name}")

    content: dict[str, bytes] = {}
    for name, entry in zip(names, entries[1:]):
        content[name] = _decompress_entry(data, entry, zlengths, block_size)

    # SNG decryption (vendored crypto, D-003 keys)
    from a2rs._vendor.rocksmith.crypto import WIN_KEY, MAC_KEY, decrypt_sng
    out = {}
    for k, v in content.items():
        if "songs/bin/generic/" in k:
            out[k] = decrypt_sng(v, WIN_KEY)
        elif "songs/bin/macos/" in k:
            out[k] = decrypt_sng(v, MAC_KEY)
        else:
            out[k] = v
    return names, out


def _decompress_entry(data: bytes, entry, zlengths: list[int], block_size: int) -> bytes:
    _, zindex, length, offset = entry
    stream = io.BytesIO(data)
    stream.seek(offset)
    out = bytearray()
    for z in zlengths[zindex:]:
        if len(out) == length:
            break
        chunk = stream.read(block_size if z == 0 else z)
        if chunk[:1] == _ZLIB_MAGIC or z == 0:
            try:
                decompressed = zlib.decompress(chunk)
            except zlib.error:
                decompressed = chunk
        else:
            decompressed = chunk
        out += decompressed
        if len(out) > length:
            raise ValueError("decompressed length exceeds declared length")
    if len(out) != length:
        raise ValueError("decompressed length mismatch")
    return bytes(out)


def _parse_xml(xml: Path):
    from defusedxml import ElementTree as DefusedET

    try:
        return DefusedET.parse(str(xml)).getroot()
    except Exception:
        return None


# ---------------------------------------------------------------------------
# content checks (D-025 item 15)
# ---------------------------------------------------------------------------

def _check_entries(names, content, report) -> None:
    problems = []
    graph_names = [n for n in names if n.endswith("_aggregategraph.nt")]
    if not graph_names:
        problems.append("no aggregate graph entry")
    else:
        basenames = {Path(n).name for n in names}
        text = content[graph_names[0]].decode("utf-8", errors="replace")
        # NTriples: <subject> <predicate> <object>. — the graph carries upstream
        # virtual paths ("/songs/bin/x.sng", "/audio/x.bnk") whose platform
        # segment ("generic", "windows") only exists in the entry list, so the
        # agreement check compares basenames.
        for line in text.splitlines():
            if ("relative-path>" not in line) and ("logpath>" not in line):
                continue
            parts = line.split(" ")
            if len(parts) < 3:
                continue
            obj = parts[2].strip()
            if not (obj.startswith('"') and obj.endswith('".')):
                continue
            path = obj.strip('".').lstrip("/")
            if path and Path(path).name not in basenames:
                problems.append(f"graph references missing entry {path}")
    manifest_names = [n for n in names if n.endswith(".json") and "/manifests/" in n]
    for m in manifest_names:
        try:
            manifest = json.loads(content[m])
        except Exception as exc:
            problems.append(f"manifest {m} unreadable: {exc}")
            continue
        for entry in manifest.get("Entries", {}).values():
            attrs = entry.get("Attributes", {})
            for field_name in ("SongBank", "PreviewBankPath"):
                rel = str(attrs.get(field_name, "")).lstrip("/")
                if rel and rel not in names:
                    problems.append(f"manifest {m} references missing {rel}")
    report.checks.append(Check("entries", not problems, "; ".join(problems[:5])))


def _sng_containers(names, content):
    from a2rs._vendor.rocksmith.sng import Song

    out = []
    for n in names:
        if n.startswith("songs/bin/generic/") and n.endswith(".sng"):
            out.append((n, Song.parse(content[n])))
    return out


def _check_sng_counts(names, content, xml_root, report) -> None:
    problems = []
    levels = xml_root.findall("levels/level")
    xml_top = max(levels, key=lambda l: int(l.get("difficulty", "0")))
    n_notes = len(xml_top.findall("notes/note"))
    n_chords = len(xml_top.findall("chords/chord"))
    for n, song in _sng_containers(names, content):
        levels_sng = song["levels"]
        top = max(levels_sng, key=lambda l: len(l["notes"]))
        got = len(top["notes"])
        if got != n_notes + n_chords:  # SNG notes fold chord entities (XmlToSngLevel)
            problems.append(f"{n}: {got} sng notes vs {n_notes}+{n_chords} xml entities")
    report.checks.append(Check("sng_counts", not problems, "; ".join(problems[:5])))


def _check_lengths(names, content, xml_root, report) -> None:
    problems = []
    xml_len = float(xml_root.findtext("songLength"))
    for n in names:
        if n.endswith(".json") and "/manifests/" in n:
            try:
                manifest = json.loads(content[n])
            except Exception:
                continue
            attrs = next(iter(manifest.get("Entries", {}).values())).get("Attributes", {})
            if abs(attrs.get("SongLength", 0.0) - xml_len) > 0.01:
                problems.append(f"{n}: SongLength {attrs.get('SongLength')} vs xml {xml_len}")
    for n, song in _sng_containers(names, content):
        if abs(song["metadata"]["songLength"] - xml_len) > 0.01:
            problems.append(f"{n}: sng songLength {song['metadata']['songLength']} vs xml {xml_len}")
    report.checks.append(Check("lengths", not problems, "; ".join(problems[:5])))


def _check_note_times(names, content, xml_root, report) -> None:
    problems = []
    xml_notes = xml_root.findall("levels/level/notes/note")
    if not xml_notes:
        report.checks.append(Check("note_times", True, "no xml notes"))
        return
    first_xml = min(float(n.get("time")) for n in xml_notes)
    last_xml = max(float(n.get("time")) + float(n.get("sustain", "0")) for n in xml_notes)
    for n, song in _sng_containers(names, content):
        top = max(song["levels"], key=lambda l: len(l["notes"]))
        notes = top["notes"]
        if not notes:
            problems.append(f"{n}: no sng notes")
            continue
        first_sng = min(x["time"] for x in notes)
        last_sng = max(x["time"] + x["sustain"] for x in notes)
        if abs(first_sng - first_xml) > 0.001 or abs(last_sng - last_xml) > 0.001:
            problems.append(f"{n}: note times differ from xml")
    report.checks.append(Check("note_times", not problems, "; ".join(problems[:5])))


def _bnk_didx_file_ids(data: bytes) -> list[int]:
    """DIDX file ids of a Wwise soundbank (same minimal parse as the test helper)."""
    pos = 0
    while pos + 8 <= len(data):
        magic = data[pos : pos + 4]
        (length,) = struct.unpack_from("<I", data, pos + 4)
        if magic == b"DIDX":
            payload = data[pos + 8 : pos + 8 + length]
            return [struct.unpack_from("<III", payload, i)[0]
                    for i in range(0, len(payload) - 11, 12)]
        pos += 8 + length
    raise ValueError("no DIDX chunk")


def _check_banks(names, content, report) -> None:
    problems = []
    wem_names = {n for n in names if n.startswith("audio/windows/") and n.endswith(".wem")}
    for n in names:
        if not (n.startswith("audio/windows/") and n.endswith(".bnk")):
            continue
        try:
            file_ids = _bnk_didx_file_ids(content[n])
        except Exception as exc:
            problems.append(f"{n}: unparseable ({exc})")
            continue
        for file_id in file_ids:
            if f"audio/windows/{file_id}.wem" not in wem_names:
                problems.append(f"{n}: DIDX file id {file_id} has no WEM entry")
    report.checks.append(Check("banks", not problems, "; ".join(problems[:5])))


def _check_key(names, content, report) -> None:
    problems = []
    stems = {n.split("_")[0] for n in names if n.endswith("_aggregategraph.nt")}
    keys = set()
    for n in names:
        if n.endswith(".json") and "/manifests/" in n:
            try:
                manifest = json.loads(content[n])
                for entry in manifest.get("Entries", {}).values():
                    keys.add(entry.get("Attributes", {}).get("SongKey", ""))
            except Exception:
                problems.append(f"{n}: unreadable manifest")
    for k in keys:
        if k.lower() not in stems:
            problems.append(f"SongKey {k} does not match package key {sorted(stems)}")
    report.checks.append(Check("key", not problems, "; ".join(problems[:5])))
