# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""Generate the deterministic stub WEM used by oracle package cases (D-029 item 3).

Layout: Wwise RIFF/WAVE header (2 ch, 48 kHz, u32@40 == 3 as Wwise.fs fixHeader
writes, sample count at byte offset 0x34 giving 42.48 s) + 72 000 zero data
bytes. The header fields were recorded from the MIT fixture
BWV0573_wwise.wem (42.48 s); `a2rs.wwise.wem_duration` reads sample_count/rate.

Deterministic: identical bytes on every run and platform.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

SAMPLE_RATE = 48_000
SAMPLE_COUNT = 2_039_020  # 42.48 s at 48 kHz (as the BWV0573_wwise.wem header)
DATA_BYTES = 72_000
FMT_PAYLOAD = (
    b"\xff\xff"  # wFormatTag = -1 (Wwise)
    + struct.pack("<H", 2)  # channels
    + struct.pack("<I", SAMPLE_RATE)
    + struct.pack("<I", 0x3D00)  # byte rate (as recorded)
    + struct.pack("<H", 0)  # block align
    + struct.pack("<H", 0)  # bits
    + struct.pack("<H", 0x30)  # cbSize = 48
    + struct.pack("<H", 0)  # wSamplesPerBlock high?
    + struct.pack("<I", 3)  # @ offset 40: fixHeader value
    + struct.pack("<I", SAMPLE_COUNT)  # @ offset 0x34: sample count
    + bytes.fromhex("d90000004c1f0a000000d402f0010000c90200008b01d402d03e0000b040000018cb69ec080b")
    # pad the fmt payload to the recorded 66 bytes (0x42)
)


def build() -> bytes:
    fmt = FMT_PAYLOAD
    if len(fmt) > 66:
        raise AssertionError(f"fmt payload too long: {len(fmt)}")
    fmt = fmt + bytes(66 - len(fmt))
    data = bytes(DATA_BYTES)
    riff_size = 4 + (8 + len(fmt)) + (8 + len(data))
    header = (
        b"RIFF"
        + struct.pack("<I", riff_size)
        + b"WAVE"
        + b"fmt "
        + struct.pack("<I", len(fmt))
        + fmt
        + b"data"
        + struct.pack("<I", len(data))
    )
    return header + data


def wem_duration(path: Path) -> float:
    """Duration in seconds: u32 sample count at offset 0x2C / u32 rate at 0x18."""
    with open(path, "rb") as fh:
        header = fh.read(0x56)
    if header[0:4] != b"RIFF" or header[8:12] != b"WAVE":
        raise ValueError(f"{path}: not a RIFF/WAVE file")
    (rate,) = struct.unpack_from("<I", header, 0x18)
    (samples,) = struct.unpack_from("<I", header, 0x2C)
    return samples / rate


def main() -> int:
    if len(sys.argv) > 2:
        duration_s = float(sys.argv[1])
        out = Path(sys.argv[2])
    else:
        duration_s = 42.48
        out = Path(__file__).parent / "generated" / "stub_42.48.wem"
    out.parent.mkdir(parents=True, exist_ok=True)
    blob = bytearray(build())
    struct.pack_into("<I", blob, 0x2C, round(duration_s * SAMPLE_RATE))
    out.write_bytes(blob)
    print(f"wrote {out} ({len(blob)} bytes, {wem_duration(out):.2f} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
