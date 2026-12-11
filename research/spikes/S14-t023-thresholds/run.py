"""Spike S14 — T-023 thresholds upper bound U (D-026 item 1, D-025 item 3).

Runs basic_pitch.inference.predict with the D-005 default parameters on the exact
make_fixtures.py T-023 note sets (guitar and bass, seed 0) and scores (onset, midi)
with mir_eval.transcription.match_notes (50 ms, 50 cents, offset_ratio=None).
U = F1 of the raw model output; thresholds = min(0.90|0.85, floor(U - 0.10, 0.01)).
If U < 0.80 for either instrument, S-003 is BLOCKED.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))

import make_fixtures  # noqa: E402

CAPS = {"guitar": 0.90, "bass": 0.85}


def measure(instrument: str, workdir: Path) -> float:
    from basic_pitch.inference import predict
    from mir_eval import transcription

    wav = make_fixtures.t023_wav(workdir, instrument)
    _, _, note_events = predict(
        str(wav),
        onset_threshold=0.5,
        frame_threshold=0.3,
        minimum_note_length=58 if instrument == "guitar" else 80,
        melodia_trick=True,
        multiple_pitch_bends=True,
    )
    ref = make_fixtures.t023_notes(instrument)
    import numpy as np

    ref_iv = np.array([[n["onset"], n["offset"]] for n in ref])
    ref_p = np.array([n["midi"] for n in ref], dtype=float)
    est_iv = np.array([[float(e[0]), float(e[1])] for e in note_events])
    est_p = np.array([float(e[2]) for e in note_events])
    matches = transcription.match_notes(
        ref_iv, ref_p, est_iv, est_p,
        onset_tolerance=0.05, pitch_tolerance=50, offset_ratio=None,
    )
    p = len(matches) / max(len(note_events), 1)
    r = len(matches) / len(ref)
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def main() -> None:
    out = {}
    with tempfile.TemporaryDirectory() as td:
        for instrument in ("guitar", "bass"):
            u = measure(instrument, Path(td))
            floor_u = round(int((u - 0.10) * 100) / 100, 2)  # floor to 0.01
            out[f"U_{instrument}"] = round(u, 4)
            out[instrument] = min(CAPS[instrument], floor_u)
            print(f"{instrument}: U={u:.4f} threshold={out[instrument]}")
    dest = ROOT / "tests" / "fixtures" / "generated" / "t023_thresholds.json"
    dest.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"wrote {dest}")
    if out["U_guitar"] < 0.80 or out["U_bass"] < 0.80:
        print("BLOCKED: U < 0.80")
        sys.exit(2)


if __name__ == "__main__":
    main()
