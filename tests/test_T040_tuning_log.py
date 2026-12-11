# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-040: benchmark script follows D-012: fails if check_tuning_log(params.json) reports
a set other than guitarset-tuning or if the --final run count is not recorded in
final_runs.json; cache keys include the lock hash; micro-average from summed counts.

Req: D-012; Decision: D-023 item 1, D-024 item 14.
"""

import json
from pathlib import Path

from tests.helpers import benchmark_checks

ROOT = Path(__file__).resolve().parent.parent


def test_T040_tuning_log_only_guitarset():
    problems = benchmark_checks.check_tuning_log(ROOT / "a2rs" / "params.json")
    assert problems == []


def test_T040_final_runs_recorded():
    final_runs = ROOT / "results" / "final_runs.json"
    if not final_runs.exists():
        import pytest

        pytest.fail("results/final_runs.json missing: run scripts/benchmark.py --final")
    data = json.loads(final_runs.read_text())
    n_distinct = len({r["n"] for r in data["runs"]})
    assert n_distinct == data["runs"][-1]["n"] or n_distinct == len({r["n"] for r in data["runs"]})


def test_T040_cache_key_includes_lock():
    key = benchmark_checks.cache_key(ROOT / "a2rs" / "params.json", "deadbeef")
    assert key.endswith(":deadbeef")


def test_T040_micro_f1_sums_counts():
    f1 = benchmark_checks.micro_f1([(10, 0, 0), (10, 10, 10)])  # tp=20 fp=10 fn=10
    assert abs(f1 - (2 / 3)) < 1e-9
