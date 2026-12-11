# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-043: report-only string/fret agreement present for guitar; GuitarSet value labelled
"in-training upper bound"; EGSet12 labelled held-out.

Req: D-012.
"""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.datasets
def test_T043_agreement_labels():
    bench = json.loads((ROOT / "results" / "benchmark.json").read_text())
    agree = bench["guitar"]["string_fret_agreement"]
    assert "guitarset" in agree and "egset12" in agree
    assert bench["guitar"]["upper_bound"]["label"] == "in-training upper bound"
    assert bench["guitar"]["heldout"]["label"] == "held-out"
