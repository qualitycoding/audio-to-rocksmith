# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-041: results/benchmark.json has P, R, F1 per instrument, N notes, bootstrap CI,
wall-clock per phase, provenance, dataset hashes.

Req: D-012; Decision: D-023 item 26, D-024 item 14.
"""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.datasets
def test_T041_benchmark_json_shape():
    bench = json.loads((ROOT / "results" / "benchmark.json").read_text())
    assert "provenance" in bench and "datasets_sha256" in bench and "wall_clock_s" in bench
    for inst in ("guitar", "bass"):
        section = bench[inst]
        if section.get("status") == "not measured":
            continue
        held = section["heldout"]
        for key in ("p", "r", "f1", "ci95", "n_notes", "f1_default_params"):
            assert key in held, f"{inst}.heldout.{key}"
        assert held["label"] == "held-out"
        assert len(held["ci95"]) == 2
