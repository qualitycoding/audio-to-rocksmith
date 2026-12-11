# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-029: default tone JSON: parsed-JSON equality of GearList, ToneDescriptors,
NameSeparator, Volume, IsCustom with the fixture; Key == "<dlc_key lower>_<guitar|bass>".

Req: D-009a; Decision: D-024 item 13, D-026 item 14.
"""

import json
from pathlib import Path

import pytest

from a2rs import arrangement
from tests.helpers import paths

FIXTURE_TONE = paths.resolve("integration_project")


def _fixture_tone(instrument: str) -> dict:
    project = json.loads(FIXTURE_TONE.read_text())
    tones = project["Tones"]
    name = "guitar" if instrument == "guitar" else "bass"
    return next(t for t in tones if t.get("Name", "").lower() == name)


@pytest.mark.parametrize("instrument", ["guitar", "bass"])
def test_T029_default_tone_matches_fixture(instrument: str):
    dlc_key = "A2RTXTIT00000000"
    tone = arrangement.default_tone(instrument, dlc_key)
    ref = _fixture_tone(instrument)
    for field in ("GearList", "ToneDescriptors", "NameSeparator", "Volume", "IsCustom"):
        assert tone[field] == ref[field], field
    assert tone["Key"] == f"{dlc_key.lower()}_{instrument}"
