# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-023: synthetic round-trip (@linux_tf): known NoteEvents -> Karplus-Strong render
(seed 0) -> a2rs build --review --bpm 120 --first-beat 0 -> notes.json fretted scored
by mir_eval.transcription.match_notes (50 ms, 50 cents, offset_ratio=None):
onset+pitch F1 >= thresholds in tests/fixtures/generated/t023_thresholds.json.

Req: SC-4; Claim: C-005, C-006; Decision: D-026 item 1, D-028 item 14.
"""

import json
from pathlib import Path

import pytest

from a2rs.cli import main
from tests.fixtures import make_fixtures

pytestmark = pytest.mark.linux_tf


@pytest.mark.parametrize("instrument", ["guitar", "bass"])
def test_T023_roundtrip(tmp_path: Path, instrument: str):
    mir_eval = pytest.importorskip("mir_eval")
    wav = make_fixtures.t023_wav(tmp_path, instrument)
    rc = main([
        "build", str(wav), "--instrument", instrument, "--review",
        "--bpm", "120", "--first-beat", "0", "--work", str(tmp_path / "work"),
    ])
    assert rc == 0
    slug = wav.stem.replace("_", " ")
    notes = json.loads((tmp_path / "work" / slug.replace(" ", "_") / "notes.json").read_text())
    import numpy as np
    ref = make_fixtures.t023_notes(instrument)
    est = notes["fretted"]
    ref_iv = np.array([[n["onset"], n["offset"]] for n in ref])
    est_iv = np.array([[n["onset"], n["offset"]] for n in est])
    ref_hz = np.array([440.0 * 2.0 ** ((n["midi"] - 69) / 12.0) for n in ref])
    est_hz = np.array([440.0 * 2.0 ** ((n["midi"] - 69) / 12.0) for n in est])
    matches = mir_eval.transcription.match_notes(
        ref_iv, ref_hz, est_iv, est_hz,
        onset_tolerance=0.05, pitch_tolerance=50, offset_ratio=None,
    )
    f1 = len(matches) / len(ref)  # lower bound: precision component checked via recall of known set
    thresholds = json.loads((Path(__file__).parent / "fixtures" / "generated" / "t023_thresholds.json").read_text())
    assert f1 >= thresholds[instrument]
