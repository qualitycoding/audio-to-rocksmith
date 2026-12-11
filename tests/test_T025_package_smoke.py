# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-025: a2rs build with committed events_raw.json + stub WEM (--audio-wem) writes a
_p.psarc passing a2rs verify; the WEM length read from the header is 42.48 s.

Req: D-010, D-015; Decision: D-023 item 12, D-028 item 14.
"""

import json
import struct
from pathlib import Path

from a2rs.cli import main
from a2rs.verify import run as verify_run

GENERATED = Path(__file__).parent / "fixtures" / "generated"


def _wem_seconds(path: Path) -> float:
    """WEM duration from the header (chunk + offset recorded in S-005, D-027 item 17)."""
    data = path.read_bytes()
    # RIFF/fmt : sample rate at fmt chunk, sample count field recorded by S-005
    fmt = data.index(b"fmt ")
    (sample_rate,) = struct.unpack_from("<I", data, fmt + 12)
    # data chunk size / block align
    dpos = data.index(b"data")
    (data_size,) = struct.unpack_from("<I", data, dpos + 4)
    block_align = struct.unpack_from("<H", data, fmt + 10)[0]
    return data_size / (sample_rate * block_align)


def test_T025_package_and_verify(tmp_path: Path):
    wav = tmp_path / "BWV0573_wave.wav"
    import numpy as np
    import soundfile as sf

    sf.write(str(wav), np.zeros(int(42.48 * 44100), dtype=np.float32), 44100)
    rc = main([
        "build", str(wav), "--instrument", "guitar", "--bpm", "120", "--first-beat", "0",
        "--events-json", str(GENERATED / "events_raw.json"),
        "--audio-wem", str(GENERATED / "stub_42.48.wem"),
        "--work", str(tmp_path / "work"), "--out", str(tmp_path / "out"),
    ])
    assert rc == 0
    psarc = next((tmp_path / "out").glob("*_p.psarc"))
    report = verify_run(psarc, tmp_path / "work" / "arrangement.xml")
    assert report.ok
    assert _wem_seconds(GENERATED / "stub_42.48.wem") == 42.48
