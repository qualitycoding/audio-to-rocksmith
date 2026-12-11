# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-073: XBlock writer output for each oracle case equals the oracle
gamexblocks/nsongs/<key>.xblock after XML canonicalisation.

Req: D-010, D-020.
"""

from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from a2rs.package.xblock import create
from tests.helpers import project_loader

CASES = ["flat_guitar", "flat_bass", "flat_capo2"]


def _canon(xml_text: str) -> str:
    root = ET.fromstring(xml_text.encode())
    return ET.tostring(root, method="c14n")


@pytest.mark.parametrize("case", CASES)
def test_T073_xblock_matches_oracle(case: str):
    project = project_loader.load_project(case)
    key = project.meta.dlc_key.lower()
    oracle = (Path(__file__).parent / "oracle" / "package" / case /
              "gamexblocks" / "nsongs" / f"{key}.xblock").read_text()
    assert _canon(create(project)) == _canon(oracle)
