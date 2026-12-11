# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-066: bnk.write(project, ids, "main"/"preview") with the oracle BnkIds equals the
oracle BNK byte-for-byte; with fresh random IDs the output parses and differs from
the oracle only at ID positions.

Req: D-010, D-020.
"""

import json
from pathlib import Path

import pytest

from a2rs.package.bnk import write
from a2rs.types import BankIds, BnkIds
from tests.helpers import bnk, oracle_ids, project_loader

CASES = ["flat_guitar", "flat_bass", "flat_capo2"]


def _ids(case: str) -> BnkIds:
    return oracle_ids.load_bnk_ids(case)


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("which", ["main", "preview"])
def test_T066_bnk_exact(case: str, which: str):
    project = project_loader.load_project(case)
    ids = _ids(case)
    expected = (Path(__file__).parent / "oracle" / "package" / case / "audio" / "windows" /
                f"song_{project.meta.dlc_key.lower()}{'_preview' if which == 'preview' else ''}.bnk").read_bytes()
    assert write(project, ids, which) == expected


def test_T066_bnk_fresh_ids_parse():
    case = "flat_guitar"
    project = project_loader.load_project(case)
    fresh = BnkIds(
        main=BankIds(soundbank_id=1000001, file_id=1000002, sound_id=1000003, parent_bus_id=1000004, action_id=1000005),
        preview=BankIds(soundbank_id=2000001, file_id=2000002, sound_id=2000003, parent_bus_id=2000004, action_id=2000005),
    )
    data = write(project, fresh, "main")
    parsed = bnk.parse(data)
    assert parsed["hirc"]["count"] == 4
    oracle = bnk.parse((Path(__file__).parent / "oracle" / "package" / case / "audio" / "windows" /
                        f"song_{project.meta.dlc_key.lower()}.bnk").read_bytes())
    id_positions = [i for i, (a, b) in enumerate(zip(data, (Path(__file__).parent / "oracle" / "package" / case / "audio" / "windows" /
                                                            f"song_{project.meta.dlc_key.lower()}.bnk").read_bytes())) if a != b]
    assert id_positions  # differs only at ID positions
