# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-074: manifest JSON + HSAN + aggregate graph + appid + toolkit.version for each
oracle package case equal the oracle entries except volatile_fields.json; showlights
compared on the beat-derived light structure only.

Req: D-010, C-030; Decision: D-023 item 7 (float32 fields via masks.FLOAT32_FIELDS).
"""

import json
from pathlib import Path

import pytest

from a2rs.package import appid, graph, hsan, toolkit
from a2rs.package.manifest import create
from tests.helpers import masks, project_loader

CASES = ["flat_guitar", "flat_bass", "flat_capo2"]


def _load(case: str, rel: str):
    return (Path(__file__).parent / "oracle" / "package" / case / rel).read_bytes()


@pytest.mark.parametrize("case", CASES)
def test_T074_manifest_matches(case: str):
    project = project_loader.load_project(case)
    arrangement = project.arrangements[0]
    got = create(project, arrangement)
    key = project.meta.dlc_key.lower()
    suffix = "bass" if arrangement.route_mask == 4 else "lead"
    oracle = json.loads(_load(case, f"manifests/songs_dlc_{key}/{key}_{suffix}.json"))
    got_t = json.loads(masks.mask_json_text(json.dumps(got)))
    ora_t = json.loads(masks.mask_json_text(json.dumps(oracle)))
    assert got_t == ora_t


@pytest.mark.parametrize("case", CASES)
def test_T074_hsan_graph_appid_toolkit(case: str):
    project = project_loader.load_project(case)
    key = project.meta.dlc_key.lower()
    assert json.loads(masks.mask_json_text(json.dumps(hsan.create(project)))) ==         json.loads(masks.mask_json_text(_load(case, f"manifests/songs_dlc_{key}/songs_dlc_{key}.hsan").decode()))
    assert masks.mask_xml_bytes(graph.create(project).encode()) ==         masks.mask_xml_bytes(_load(case, f"{key}_aggregategraph.nt"))
    assert appid.create() == _load(case, "appid.appid").decode()
    assert toolkit.create(project) == _load(case, "toolkit.version").decode()
