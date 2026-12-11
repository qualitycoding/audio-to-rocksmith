# FROZEN — see tests/FROZEN_MANIFEST.sha256 — do not edit (Test Challenge Rule)
"""T-054: pip-audit -r requirements-linux.lock shows zero un-waived advisories of any
severity (waivers in SECURITY.md, lines `WAIVER <ID> <severity> <reason>`).

Req: D-021, D-027 item 27; CI job with network (S-024's audit.yml is the canonical wiring).
"""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_T054_pip_audit_clean():
    pip_audit = shutil.which("pip-audit")
    if pip_audit is None:
        pytest.fail("pip-audit not installed (it is in requirements-dev.lock)")
    waivers = []
    security = ROOT / "SECURITY.md"
    if security.exists():
        for line in security.read_text().splitlines():
            if line.startswith("WAIVER "):
                parts = line.split()
                if len(parts) >= 2:
                    waivers.extend(["--ignore-vuln", parts[1]])
    proc = subprocess.run(
        [pip_audit, "-r", str(ROOT / "requirements-linux.lock"), *waivers],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
