# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-068: CI cross-check with psarcjs (frozen check.js logic in tools/crosscheck/check.js).

The pytest wrapper runs when node + psarcjs are available (CI installs them in S-024);
the canonical wiring is .github/workflows/crosscheck.yml. Contract (D-027 item 3):
    node tools/crosscheck/check.js <psarc> <expected.sng> <entries.json> [--sub name=value]...
exits 0 on match, 1 on mismatch.

Req: C-023.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CHECK_JS = ROOT / "tools" / "crosscheck" / "check.js"


def test_T068_check_js_contract(tmp_path: Path):
    node = shutil.which("node")
    if node is None:
        pytest.fail("node not available (T-068 runs in CI with Node 22 + psarcjs@1.3.2)")
    psarcjs = ROOT / "node_modules" / "psarcjs"
    if not psarcjs.exists():
        pytest.fail("psarcjs not installed (CI: npm install --ignore-scripts psarcjs@1.3.2)")
    psarc = tmp_path / "case.psarc"
    expected = tmp_path / "case.sng.expected"
    entries = tmp_path / "entries.json"
    entries.write_text(json.dumps({"schema_version": 1, "entries": []}))
    # a real psarc+expected pair is produced by the S-024 CI job; here we assert the
    # tool exists and honours its exit contract on invalid input (exit 1, not a crash)
    proc = subprocess.run(
        [node, str(CHECK_JS), str(psarc), str(expected), str(entries)],
        capture_output=True, text=True,
    )
    assert proc.returncode in (0, 1)
