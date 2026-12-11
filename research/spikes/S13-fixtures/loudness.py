"""Spike S13 (fixtures) — BWV0573 loudness record for T-069 (D-025 item 10, D-027 item 7).

Integrated BS.1770 loudness L (pyloudnorm) for the wav/ogg/flac variants and
volume = round_half_away_from_zero(-16 - L, 1). Output: tests/fixtures/generated/loudness.json.
"""

from __future__ import annotations

import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
from helpers import paths  # noqa: E402

VARIANTS = {"wav": "bwv0573_wave", "ogg": "bwv0573_ogg", "flac": "bwv0573_flac"}


def round_half_away(x: float, digits: int) -> float:
    return float(Decimal(str(x)).quantize(Decimal("1." + "0" * digits), rounding=ROUND_HALF_UP))


def main() -> None:
    import soundfile as sf
    import pyloudnorm as pyln

    out = {}
    for name, logical in VARIANTS.items():
        audio, sr = sf.read(str(paths.resolve(logical)), dtype="float32")
        meter = pyln.Meter(sr)
        L = meter.integrated_loudness(audio)
        out[name] = {"L": round(float(L), 2), "volume": round_half_away(-16.0 - float(L), 1)}
    dest = ROOT / "tests" / "fixtures" / "generated" / "loudness.json"
    dest.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
