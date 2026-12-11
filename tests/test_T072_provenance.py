# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-072 provenance variants (D-014).

- T-072a (S-011): provenance.collect(cli_args) returns every D-014 field with the
  SCHEMAS.md types ("unknown" accepted for commit).
- T-072b (S-018): notes.json and report.json contain the provenance object and
  validate against SCHEMAS.md (key/type list in tests/helpers/schemas.py).
"""

import json
from pathlib import Path

from a2rs.cli import main
from a2rs.provenance import collect
from tests.fixtures import make_fixtures
from tests.helpers import schemas


def test_T072a_all_fields():
    prov = collect({"instrument": "guitar"})
    for key, typ in schemas.PROVENANCE_KEYS.items():
        assert key in prov, key
        assert isinstance(prov[key], typ), (key, type(prov[key]))


def _check(obj: dict, keys: dict, where: str) -> None:
    for key, typ in keys.items():
        assert key in obj, f"{where}.{key}"
        assert isinstance(obj[key], typ), f"{where}.{key}: {type(obj[key])}"


def test_T072b_notes_and_report_schema(tmp_path: Path):
    wav = make_fixtures.t023_wav(tmp_path, "guitar")
    rc = main(["build", str(wav), "--instrument", "guitar", "--review",
               "--bpm", "120", "--first-beat", "0", "--work", str(tmp_path / "work")])
    assert rc == 0
    notes = json.loads((tmp_path / "work" / "notes.json").read_text())
    report = json.loads((tmp_path / "work" / "report.json").read_text())
    _check(notes, schemas.NOTES_JSON_KEYS, "notes")
    _check(report, schemas.REPORT_JSON_KEYS, "report")
    _check(report["lead_in"], schemas.REPORT_LEAD_IN_KEYS, "report.lead_in")
    _check(report["grid"], schemas.REPORT_GRID_KEYS, "report.grid")
    _check(report["counts"], schemas.REPORT_COUNTS_KEYS, "report.counts")
    _check(report["quality"], schemas.REPORT_QUALITY_KEYS, "report.quality")
    for e in notes["events"]:
        _check(e, schemas.NOTES_EVENT_KEYS, "notes.events")
    for e in notes["fretted"]:
        _check(e, schemas.NOTES_FRETTED_KEYS, "notes.fretted")
    for stage in report["stages"]:
        _check(stage, schemas.REPORT_STAGE_KEYS, "report.stages")
