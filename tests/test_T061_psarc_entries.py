# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-061: entry set equals tests/expected/psarc_entries_{guitar,bass}.json with
key/arrangement names substituted and audio/windows/<digits>.wem normalised to
<fileid>; showlights present; songs/arr/<key>_<arr>.xml absent.

Req: C-002; Decision: D-028 item 20 (placeholder tokens).
"""

import json
from pathlib import Path

import pytest

from tests.helpers import psarc

EXPECTED = Path(__file__).parent / "expected"
CASES = {"guitar": ("flat_guitar", "a2ra2rsxflatg536bc544", "lead"),
         "bass": ("flat_bass", "a2ra2rsxflatb536bc544", "bass")}


def _entries(psarc_path: Path) -> set[str]:
    from a2rs._vendor.rocksmith.psarc import PSARC

    arc = PSARC(str(psarc_path))
    return set(arc.file_names())


@pytest.mark.parametrize("instrument", ["guitar", "bass"])
def test_T061_entry_set(tmp_path: Path, instrument: str):
    case, key, arr = CASES[instrument]
    expected = {e.replace("<key>", key).replace("<arr>", arr)
                for e in json.loads((EXPECTED / f"psarc_entries_{instrument}.json").read_text())["entries"]}
    built = tmp_path / f"{key}_p.psarc"
    _build_case(built, case)
    entries = _entries(built)
    # normalise the random WEM name
    entries = {e if not (e.startswith("audio/windows/") and e.endswith(".wem")) else "audio/windows/<fileid>.wem"
               for e in entries}
    assert entries == expected
    assert any(e.endswith("_showlights.xml") for e in entries)
    assert not any(e.startswith("songs/arr/") and not e.endswith("_showlights.xml") for e in entries)


def _build_case(out: Path, case: str) -> None:
    """Build the oracle case package with the oracle IDs (T-066's path)."""
    from a2rs.package.build import build
    from tests.helpers import oracle_ids, project_loader
    project = project_loader.load_project(case)
    build(project, out.parent, ids=oracle_ids.load_bnk_ids(case))
    assert out.exists()
