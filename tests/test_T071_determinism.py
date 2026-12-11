# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-071: two --review runs with separate fresh work dirs -> byte-identical notes.json
and arrangement.xml (excluding provenance timestamp and lastConversionDateTime).

Req: D-014; Decision: D-024 item 16, D-025 item 1.
"""

import json
import re
from pathlib import Path

from a2rs.pipeline import RunArgs, run
from tests.fixtures import make_fixtures
from tests.helpers import masks


def _notes(work: Path) -> str:
    return json.dumps(masks.strip_provenance(json.loads((work / "notes.json").read_text())), sort_keys=True)


def _xml(work: Path) -> bytes:
    text = (work / "arrangement.xml").read_text()
    text = re.sub(r'lastConversionDateTime="[^"]*"', 'lastConversionDateTime=""', text)
    return text.encode()


def test_T071_determinism(tmp_path: Path):
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    args1 = RunArgs(stem=wav, instrument="guitar", review=True, bpm=120.0, first_beat=0.0,
                    work=tmp_path / "w1")
    args2 = RunArgs(stem=wav, instrument="guitar", review=True, bpm=120.0, first_beat=0.0,
                    work=tmp_path / "w2")
    run(args1)
    run(args2)
    assert _notes(tmp_path / "w1") == _notes(tmp_path / "w2")
    assert _xml(tmp_path / "w1") == _xml(tmp_path / "w2")
