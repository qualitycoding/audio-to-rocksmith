# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-042: validity: processed + excluded equals the split size (GuitarSet 360 = 358 + 2
pre-excluded, EGSet12 12, Slakh 151); excluded items listed with reasons.

Req: D-012; Decision: D-024 item 14.
"""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.datasets
def test_T042_split_counts():
    bench = json.loads((ROOT / "results" / "benchmark.json").read_text())
    g = bench["guitar"]
    processed = g["upper_bound"]["n_excerpts"]
    excluded = g["upper_bound"]["excluded"]
    assert processed + len(excluded) == 360
    assert {e["id"] for e in excluded} == {"04_BN3-154-E_comp", "04_Jazz1-200-B_comp"}
    assert all(e["reason"] for e in excluded)
    held = g["heldout"]
    assert held["n_pieces"] + len(held.get("excluded", [])) == 12
    b = bench["bass"]
    if b.get("status") != "not measured":
        assert b["n_tracks"] + len(b.get("excluded", [])) == 151
