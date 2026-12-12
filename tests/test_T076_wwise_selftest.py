# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-076: WEM from a2rs.wwise has RIFF/WAVE, 48 kHz, 2 channels, u32@40 == 3; timeout
-> WwiseFailed. The real-host variant is marked wwise_host (S-023); the fake-console
variant is a normal test.

Req: D-019.
"""

import struct
from pathlib import Path

import pytest

from a2rs import wwise


def _check_wem_header(path: Path) -> None:
    data = path.read_bytes()
    assert data[:4] == b"RIFF"
    assert data[8:12] == b"WAVE"
    fmt = data.index(b"fmt ")
    (channels,) = struct.unpack_from("<H", data, fmt + 10)
    (sample_rate,) = struct.unpack_from("<I", data, fmt + 12)
    assert channels == 2
    assert sample_rate == 48000
    (u32,) = struct.unpack_from("<I", data, 40)
    assert u32 == 3


def test_T076_fake_console(tmp_path: Path):
    """scripts/wwise_selftest.py --wav X --out Y exits 0 against the fake console."""
    import subprocess
    import sys

    wav = tmp_path / "in.wav"
    import numpy as np
    import soundfile as sf

    sf.write(str(wav), np.zeros(48000, dtype=np.float32), 48000)
    out = tmp_path / "out.wem"
    proc = subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent.parent / "scripts" / "wwise_selftest.py"),
         "--wav", str(wav), "--out", str(out)],
        capture_output=True, text=True,
        env={**__import__("os").environ, "WWISEROOT": str(tmp_path / "fake_wwise"),
             "A2RS_WWISE_SEARCH": "none", "A2RS_WWISE_CONSOLE": str(tmp_path / "fake_wwise" / "WwiseConsole"),
             "A2RS_WWISE_VERSION": "2021", "A2RS_WWISE_RUNNER": "direct"},
    )
    assert proc.returncode == 0, proc.stderr
    _check_wem_header(out)


@pytest.mark.wwise_host
def test_T076_real_host(tmp_path: Path):
    wwise.convert(tmp_path / "in.wav", tmp_path / "out.wem")
    _check_wem_header(tmp_path / "out.wem")
