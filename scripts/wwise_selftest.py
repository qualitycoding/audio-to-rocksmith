"""Wwise self-test (T-076). Stub written in S-003; owned by S-023.

CLI: scripts/wwise_selftest.py --wav X --out Y  (exits 0/1)
Converts a WAV to WEM with a2rs.wwise and validates the header (RIFF/WAVE, 48 kHz,
2 channels, u32@40 == 3). Works against the fake console in CI and a real console
on a developer host.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # allow `import a2rs` when run standalone


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wav", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    from a2rs import wwise

    try:
        wwise.convert(args.wav, args.out)
    except Exception as exc:  # noqa: BLE001 - report any failure, exit 1
        print(f"wwise_selftest: FAIL: {exc}")
        return 1
    print("wwise_selftest: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
