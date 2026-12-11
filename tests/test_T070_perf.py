# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-070: 4-min fixture end-to-end: real transcription to arrangement.xml (--review),
then packaging with a 240 s stub WEM; total time (both phases) < 30 min, peak RSS
(max of the two phases) < 4 GB at 4 threads (reference machine in results/perf.json).

Req: NFR-1; Decision: D-023 item 14, D-027 item 13.
"""

import json
import resource
import time
from pathlib import Path

from a2rs.cli import main
from tests.fixtures import make_fixtures

GENERATED = Path(__file__).parent / "fixtures" / "generated"
PERF = Path(__file__).resolve().parent.parent / "results" / "perf.json"


def _rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def _record(case: str, seconds: float, rss: float) -> None:
    PERF.parent.mkdir(exist_ok=True)
    rows = json.loads(PERF.read_text()) if PERF.exists() else []
    rows.append({"case": case, "seconds": seconds, "peak_rss_mb": rss, "machine": "local"})
    PERF.write_text(json.dumps(rows, indent=2))


def test_T070_end_to_end_perf(tmp_path: Path):
    wav = make_fixtures.t070_wav(tmp_path)
    t0 = time.monotonic()
    rc = main(["build", str(wav), "--instrument", "guitar", "--review",
               "--bpm", "120", "--first-beat", "0", "--work", str(tmp_path / "work")])
    phase1 = time.monotonic() - t0
    assert rc == 0
    assert (tmp_path / "work" / "arrangement.xml").exists()

    t0 = time.monotonic()
    rc = main([
        "build", str(wav), "--instrument", "guitar", "--bpm", "120", "--first-beat", "0",
        "--events-json", str(tmp_path / "work" / "events_raw.json"),
        "--audio-wem", str(GENERATED / "stub_42.48.wem") if False else str(_stub240(tmp_path)),
        "--work", str(tmp_path / "work"), "--out", str(tmp_path / "out"),
    ])
    phase2 = time.monotonic() - t0
    assert rc == 0
    rss = _rss_mb()
    _record("t070", phase1 + phase2, rss)
    assert phase1 + phase2 < 30 * 60
    assert rss < 4096


def _stub240(tmp_path: Path) -> Path:
    """240 s stub WEM rendered by the committed stub generator (D-023 item 4)."""
    import subprocess
    import sys

    out = tmp_path / "stub_240.wem"
    subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "make_stub_wem.py"),
         "240", str(out)],
        check=True,
    )
    return out
