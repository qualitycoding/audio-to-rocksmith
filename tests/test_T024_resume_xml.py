# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-024: --review stops after writing notes.mid, arrangement.xml, pianoroll.png,
notes.json, report.json; --resume-from xml on the unedited XML writes
arrangement.regen.xml whose FretNote list equals the original's (frozen helper
read_fretnotes, compared as JSON) and leaves arrangement.xml byte-unchanged.

Req: D-013; Decision: D-026 items 3-4.
"""

import json
from pathlib import Path

from a2rs.cli import main
from a2rs.pipeline import RunArgs
from a2rs.pipeline import run as pipeline_run
from tests.fixtures import make_fixtures
from tests.helpers import arrangement


def _run_review(tmp_path: Path) -> Path:
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    work = tmp_path / "work"
    rc = main(["build", str(wav), "--instrument", "guitar", "--review",
               "--bpm", "120", "--first-beat", "0", "--work", str(work)])
    assert rc == 0
    return work


def test_T024_review_artifacts(tmp_path: Path):
    work = _run_review(tmp_path)
    for name in ("notes.mid", "arrangement.xml", "pianoroll.png", "notes.json", "report.json"):
        assert (work / name).exists(), name


def test_T024_resume_from_xml(tmp_path: Path):
    work = _run_review(tmp_path)
    xml_path = work / "arrangement.xml"
    before = xml_path.read_bytes()
    rc = main(["build", "dummy", "--resume-from", "xml", "--work", str(work)])
    assert rc == 0
    assert xml_path.read_bytes() == before
    regen = work / "arrangement.regen.xml"
    assert regen.exists()
    a = arrangement.read_fretnotes(xml_path)
    b = arrangement.read_fretnotes(regen)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
