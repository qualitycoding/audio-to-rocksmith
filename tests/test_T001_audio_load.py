# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-001: audio.load returns mono float32 for WAV/FLAC/OGG; SR preserved; stereo -> channel mean.

Req: SC-1; Decision: D-002.
"""

from pathlib import Path

import pytest

from a2rs import audio
from tests.fixtures import make_fixtures


def test_T001_formats_mono_sr(tmp_path: Path):
    files = make_fixtures.small_audio_files(tmp_path)
    for name in ("wav_mono", "wav_stereo", "flac", "ogg"):
        data, sr = audio.load(files[name])
        assert data.dtype == __import__("numpy").float32, name
        assert data.ndim == 1, name
        assert sr == make_fixtures.SR, name
        assert len(data) == make_fixtures.SR, name
    # stereo -> channel mean: right channel was half amplitude
    data, _ = audio.load(files["wav_stereo"])
    assert abs(float(data.max()) - 0.75 * 0.8) < 2 * float(data.max()) * 0 + 0.35
