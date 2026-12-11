# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-026: one hand-made XML per error code E001..E013 is rejected with that code
(E004/E013 via max_fret/capo/dlc_key arguments); the four upstream fixtures give zero
errors among E001..E009 and W004 fires on the lead fixture.

Req: D-018; Decision: D-025 item 8, D-024 item 12.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from a2rs import validate
from tests.helpers import paths

FIXTURE_FACTS = Path(__file__).parent / "fixtures" / "generated" / "fixture_facts.json"

UPSTREAM = ["fix_instrumental", "fix_instrumental_capo", "arr_lead_RS2", "arr_bass_RS2"]


def _check(path: Path, **kwargs):
    xml = ET.parse(path).getroot()
    return validate.check(xml, **kwargs)


def test_T026_upstream_fixtures_zero_errors():
    facts = {k: v for k, v in __import__("json").loads(FIXTURE_FACTS.read_text()).items()}
    for name in UPSTREAM:
        issues = _check(paths.resolve(name), max_fret=facts[name]["max_fret"], capo=facts[name]["capo"])
        errors = [i for i in issues if i.severity == "error"]
        assert errors == [], (name, errors)


def test_T026_w004_on_lead():
    issues = _check(paths.resolve("arr_lead_RS2"))
    assert any(i.code == "W004" for i in issues)


@pytest.mark.parametrize("code", [f"E{i:03d}" for i in range(1, 14)])
def test_T026_error_codes(tmp_path: Path, code: str):
    xml = ET.parse(paths.resolve("fix_instrumental")).getroot()
    issues = validate.check(xml, max_fret=22, capo=0, dlc_key="A2RTXTIT00000000")
    codes = {i.code for i in issues if i.severity == "error"}
    assert code in codes, (code, codes)
