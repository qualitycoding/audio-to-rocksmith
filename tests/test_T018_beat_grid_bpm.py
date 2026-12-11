# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-018: < 8 beats without --bpm raises BeatGridError; bpm=100 gives a constant
grid from first_beat (default first onset) to the audio end with every IBI = 0.6 s;
with bpm given and beats detectable, the same constant grid, no snapping.

Req: D-006.
"""

from pathlib import Path

import pytest

from a2rs import beats
from a2rs.errors import BeatGridError
from tests.fixtures import make_fixtures


def test_T018_too_few_beats_no_bpm(tmp_path: Path):
    import soundfile as sf

    audio, sr = sf.read(str(make_fixtures.sparse_audio(tmp_path)), dtype="float32")
    with pytest.raises(BeatGridError):
        beats.grid(audio, sr)


def test_T018_constant_grid_default_first_onset(tmp_path: Path):
    import soundfile as sf

    audio, sr = sf.read(str(make_fixtures.sparse_audio(tmp_path)), dtype="float32")
    grid = beats.grid(audio, sr, bpm=100)
    # default first_beat = first detected onset (0.5 s)
    expected = [0.5 + 0.6 * i for i in range(3)]  # to the 2 s audio end
    assert len(grid.beats) == len(expected)
    for got, want in zip(grid.beats, expected):
        assert got == pytest.approx(want, abs=1e-9)


def test_T018_constant_grid_no_snapping(tmp_path: Path):
    """With bpm given and beats detectable: same constant grid, no snapping."""
    import soundfile as sf

    files = make_fixtures.beat_fixtures(tmp_path)
    audio, sr = sf.read(str(files["riff_120"]), dtype="float32")
    grid = beats.grid(audio, sr, bpm=100, first_beat=0.0)
    ibi = 0.6
    n = int(30.0 / ibi)
    assert len(grid.beats) == n
    for i, b in enumerate(grid.beats):
        assert b == pytest.approx(i * ibi, abs=1e-9)
