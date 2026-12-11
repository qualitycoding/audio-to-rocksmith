# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-017: beats.grid on the five S10 fixtures: every true beat within 20 ms of an
estimated beat; downbeats every 4th beat.

Req: D-006; Claim: C-031.
"""

from pathlib import Path

import pytest

from a2rs import beats
from tests.fixtures import make_fixtures


@pytest.mark.parametrize("name", list(make_fixtures.beat_grids()))
def test_T017_beats_within_20ms(tmp_path: Path, name: str):
    files = make_fixtures.beat_fixtures(tmp_path)
    import soundfile as sf

    audio, sr = sf.read(str(files[name]), dtype="float32")
    grid = beats.grid(audio, sr)
    truth = make_fixtures.beat_grids()[name]
    # DEV-025a: drifting fixtures carry their exact rendered beat times; steady
    # fixtures remain reconstructable from (bpm, first_beat).
    true_beats = list(truth.get("beats") or (
        truth["first_beat"] + i * (60.0 / truth["bpm"])
        for i in range(int((30.0 - truth["first_beat"]) / (60.0 / truth["bpm"])))
    ))
    assert len(grid.beats) >= len(true_beats)
    for t in true_beats:
        assert min(abs(b - t) for b in grid.beats) <= 0.020, (name, t)
    # downbeats every 4th beat
    downs = sorted(grid.downbeats)
    for a, b in zip(downs, downs[1:]):
        assert b - a == 4
