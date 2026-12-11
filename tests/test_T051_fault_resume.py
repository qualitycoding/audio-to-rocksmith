# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-051: fault_hook raises at transcribe:done; rerun resumes from work/<slug>/state.json;
notes.json and arrangement.xml byte-identical to an uninterrupted run (provenance stripped).

Req: D-013, D-014; Decision: D-025 items 1-2.
"""

import json
from pathlib import Path

from a2rs.pipeline import RunArgs, run
from tests.fixtures import make_fixtures
from tests.helpers import masks


def _args(tmp_path: Path, work: Path) -> RunArgs:
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    return RunArgs(stem=wav, instrument="guitar", review=True, bpm=120.0, first_beat=0.0, work=work)


def _strip(path: Path) -> str:
    return json.dumps(masks.strip_provenance(json.loads(path.read_text())), sort_keys=True)


def test_T051_fault_and_resume(tmp_path: Path):
    work_ref = tmp_path / "ref"
    ref = run(_args(tmp_path, work_ref))

    work = tmp_path / "work"

    def hook(stage: str) -> None:
        if stage == "transcribe:done":
            raise RuntimeError("injected fault")

    try:
        run(_args(tmp_path, work), fault_hook=hook)
        raise AssertionError("expected fault")
    except RuntimeError:
        pass
    assert (work / "state.json").exists()
    out = run(_args(tmp_path, work))  # plain auto-resume
    assert out == ref
    slug = work.name
    assert _strip(work / "notes.json") == _strip(work_ref / "notes.json")
    assert (work / "arrangement.xml").read_bytes() == (work_ref / "arrangement.xml").read_bytes()
